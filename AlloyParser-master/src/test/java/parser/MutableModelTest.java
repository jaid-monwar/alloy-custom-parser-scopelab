package parser;

import static org.junit.Assert.*;

import alloyfl.coverage.util.SubtreeMatcher;
import edu.mit.csail.sdg.alloy4.A4Reporter;
import edu.mit.csail.sdg.ast.Command;
import edu.mit.csail.sdg.parser.CompModule;
import edu.mit.csail.sdg.parser.CompUtil;
import edu.mit.csail.sdg.translator.A4Options;
import edu.mit.csail.sdg.translator.TranslateAlloyToKodkod;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.Arrays;
import kodkod.engine.satlab.SATFactory;
import org.junit.Test;
import parser.ast.nodes.FieldDecl;
import parser.ast.nodes.ModelUnit;
import parser.ast.nodes.ParamDecl;
import parser.ast.nodes.SigDecl;
import parser.ast.nodes.UnaryExpr;
import parser.ast.nodes.VarDecl;
import parser.ast.visitor.CloneVisitor;
import parser.ast.visitor.PrettyStringVisitor;
import parser.ast.visitor.VoidVisitorAdapter;

public class MutableModelTest {
  private CompModule parse(String source) throws Exception {
    return CompUtil.parseEverything_fromString(A4Reporter.NOP, source);
  }

  private ModelUnit model(String source) throws Exception {
    return new ModelUnit(null, parse(source));
  }

  private String print(ModelUnit model) {
    return model.accept(new PrettyStringVisitor(), null);
  }

  private boolean solve(String source) throws Exception {
    CompModule module = parse(source);
    A4Options options = new A4Options();
    options.solver = SATFactory.get("sat4j");
    Command command = module.getAllCommands().get(module.getAllCommands().size() - 1);
    return TranslateAlloyToKodkod.execute_command(A4Reporter.NOP,
        module.getAllReachableSigs(), command, options).satisfiable();
  }

  @Test
  public void demonstrationModelAllowsBothKindsOfChange() throws Exception {
    String source = resource("declarations");
    String printed = print(model(source));
    assertEquals(printed, print(model(printed)));
    assertTrue(solve(source));
    assertTrue(solve(printed));
  }

  @Test
  public void signatureSubsetAndFieldCanActuallyChangeAfterRoundTrip() throws Exception {
    String[] sources = {
        "var sig A {} pred changes { no A and after some A } run changes for 2 but 2 steps",
        "sig A {} var sig B in A {} pred changes { no B and after some B } "
            + "run changes for 2 but 2 steps",
        "sig A { var link: set A } pred changes { no link and after some link } "
            + "run changes for 2 but 2 steps"
    };
    for (String source : sources) {
      ModelUnit original = model(source);
      ModelUnit clone = (ModelUnit) original.accept(new CloneVisitor(), null);
      assertTrue("The mutable declaration must allow a changing trace", solve(source));
      assertTrue(solve(print(original)));
      assertTrue(solve(print(clone)));
      for (SigDecl signature : clone.getSigDeclList()) {
        signature.setMutable(false);
        signature.getFieldList().forEach(field -> field.setMutable(false));
      }
      assertFalse("This witness must become impossible if var is lost", solve(print(clone)));
    }
  }

  @Test
  public void fieldBoundDisjointnessIsSemanticallyPreserved() throws Exception {
    String source = "sig Target {} sig Owner { var link: disj set Target } "
        + "pred overlap { some disj x,y: Owner | some (x.link & y.link) } "
        + "run overlap for 2 but 1 steps";
    ModelUnit original = model(source);
    assertFalse(solve(source));
    assertFalse(solve(print(original)));
    ModelUnit clone = (ModelUnit) original.accept(new CloneVisitor(), null);
    clone.getSigDeclList().stream().filter(s -> s.getName().equals("Owner"))
        .findFirst().get().getFieldList().get(0).setDisjointExpr(false);
    assertTrue("The test must detect dropping bound disjointness", solve(print(clone)));
  }

  @Test
  public void matchingDistinguishesStaticAndMutableSignaturesAndFields() throws Exception {
    SigDecl fixed = model("sig A {}").getSigDeclList().get(0);
    SigDecl changing = model("var sig A {}").getSigDeclList().get(0);
    assertFalse(new SubtreeMatcher().matches(fixed, changing));
    assertFalse(new SubtreeMatcher().matches(changing, fixed));
    FieldDecl fixedField = model("sig A { link: set A }").getSigDeclList().get(0).getFieldList().get(0);
    FieldDecl mutableField = model("sig A { var link: set A }").getSigDeclList().get(0).getFieldList().get(0);
    assertFalse(new SubtreeMatcher().matches(fixedField, mutableField));
    assertFalse(new SubtreeMatcher().matches(mutableField, fixedField));
    FieldDecl disjoint = model("sig A { var link: disj set A }").getSigDeclList().get(0).getFieldList().get(0);
    assertFalse(new SubtreeMatcher().matches(mutableField, disjoint));
    ModelUnit original = model("sig A { var link: set A } var sig B in A {} "
        + "pred p { always no link } run p for 2 but 2 steps");
    assertTrue(new SubtreeMatcher().matches(original, model(print(original))));
    assertTrue(new SubtreeMatcher().matches(original,
        (ModelUnit) original.accept(new CloneVisitor(), null)));
  }

  @Test
  public void parametersAndQuantifiedVariablesStayOrdinaryDeclarations() throws Exception {
    ModelUnit original = model("var sig A {} pred p[x: A] { all y: A | y in A } run p");
    int[] counts = {0, 0};
    VoidVisitorAdapter<Void> visitor = new VoidVisitorAdapter<Void>() {
      @Override
      public void visit(ParamDecl n, Void arg) {
        assertFalse(n.isMutable());
        counts[0]++;
        super.visit(n, arg);
      }

      @Override
      public void visit(VarDecl n, Void arg) {
        assertFalse(n.isMutable());
        counts[1]++;
        super.visit(n, arg);
      }
    };
    original.accept(visitor, null);
    ((ModelUnit) original.accept(new CloneVisitor(), null)).accept(visitor, null);
    assertArrayEquals(new int[] {2, 2}, counts);
  }

  @Test
  public void primedCompositeExpressionsKeepPostfixPlacementAndNesting() throws Exception {
    String[] expressions = {"link'", "(link + link)'", "(A.link)'", "link''"};
    for (String expression : expressions) {
      String source = "sig A { var link: set A } pred p { some " + expression + " } run p";
      ModelUnit original = model(source);
      String printed = print(original);
      assertEquals(printed, print(model(printed)));
      assertEquals(printed, print((ModelUnit) original.accept(new CloneVisitor(), null)));
      int[] primes = {0};
      original.accept(new VoidVisitorAdapter<Void>() {
        @Override
        public void visit(UnaryExpr n, Void arg) {
          if (n.getOp() == UnaryExpr.UnaryOp.PRIME) {
            primes[0]++;
            assertNotNull(n.getType());
            assertSame(n, n.getSub().getParent());
            assertEquals(Arrays.asList(n.getSub()), n.getChildren());
            if (parser.util.AlloyUtil.isHomogeneous(n.getType())) {
              // UOI expects a wrapper around every homogeneous binary relation.
              assertTrue(n.getParent() instanceof UnaryExpr);
              assertEquals(UnaryExpr.UnaryOp.NOOP, ((UnaryExpr) n.getParent()).getOp());
            }
          }
          super.visit(n, arg);
        }
      }, null);
      assertEquals(expression.equals("link''") ? 2 : 1, primes[0]);
      String body = original.getPredDeclList().get(0).getBody().accept(new PrettyStringVisitor(), null);
      String comparison = "sig A { var link: set A } assert preserved { always "
          + "((some " + expression + ") iff " + body + ") } "
          + "check preserved for 2 but 1..3 steps";
      assertFalse(solve(comparison));
    }
  }

  @Test
  public void suppliedTemporalModelsPrintReparseAndCloneWithVarIntact() throws Exception {
    for (String name : new String[] {"train-station", "trash"}) {
      String source = resource(name);
      ModelUnit original = model(source);
      String printed = print(original);
      assertEquals(printed, print(model(printed)));
      assertEquals(printed, print((ModelUnit) original.accept(new CloneVisitor(), null)));
      long mutableSigs = original.getSigDeclList().stream().filter(SigDecl::isMutable).count();
      long mutableFields = original.getSigDeclList().stream().flatMap(s -> s.getFieldList().stream())
          .filter(FieldDecl::isMutable).count();
      assertEquals(name.equals("trash") ? 3L : 1L, mutableSigs);
      assertEquals(1L, mutableFields);
      assertEquals(name.equals("trash") ? 20L : 18L, original.getPredDeclList().stream()
          .filter(p -> !p.getName().contains("Default")).count());
    }
  }

  @Test
  public void suppliedModelsKeepEveryPredicateResultWithinTheCheckedBounds() throws Exception {
    for (String name : new String[] {"train-station", "trash"}) {
      String source = resource(name);
      ModelUnit original = model(source);
      String printed = print(original);
      for (parser.ast.nodes.Predicate predicate : original.getPredDeclList()) {
        if (predicate.getName().contains("Default")) continue;
        String command = "\nrun " + predicate.getName() + " for 2 but 1..3 steps";
        assertEquals(name + ": " + predicate.getName(), solve(source + command), solve(printed + command));
      }
    }
  }

  private String resource(String name) throws Exception {
    return new String(Files.readAllBytes(Paths.get(getClass()
        .getResource("/mutable/" + name + ".als").toURI())), java.nio.charset.StandardCharsets.UTF_8);
  }
}
