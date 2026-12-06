package parser;

import static org.junit.Assert.*;

import alloyfl.coverage.util.UnsatAnalyzer;
import edu.mit.csail.sdg.alloy4.A4Reporter;
import edu.mit.csail.sdg.alloy4.Err;
import edu.mit.csail.sdg.ast.Command;
import edu.mit.csail.sdg.parser.CompModule;
import edu.mit.csail.sdg.parser.CompUtil;
import edu.mit.csail.sdg.translator.A4Solution;
import edu.mit.csail.sdg.translator.TranslateAlloyToKodkod;
import java.nio.file.Paths;
import java.util.Collection;
import java.util.HashSet;
import java.util.Set;
import org.junit.Test;
import parser.ast.nodes.BinaryFormula;
import parser.ast.nodes.ExprOrFormula;
import parser.ast.nodes.ModelUnit;
import parser.ast.nodes.Node;
import parser.ast.nodes.UnaryFormula;
import parser.ast.visitor.CloneVisitor;
import parser.ast.visitor.GenericVisitor;
import parser.ast.visitor.PrettyStringVisitor;
import parser.ast.visitor.VoidVisitor;
import parser.ast.visitor.VoidVisitorAdapter;
import parser.etc.NodeMap;
import parser.opt.Opt;

public class TemporalModelTest {
  private CompModule parse(String source) throws Err {
    return CompUtil.parseEverything_fromString(A4Reporter.NOP, source);
  }

  private String print(CompModule module) {
    return new ModelUnit(null, module).accept(new PrettyStringVisitor(), null);
  }

  @Test
  public void completeModelRoundTripIncludesAllOperatorsFactsAssertionsAndCommands()
      throws Exception {
    String fixture = Paths.get(getClass().getResource("/temporal/operators.als").toURI())
        .toString();
    CompModule module = CompUtil.parseEverything_fromFile(A4Reporter.NOP, null, fixture);
    ModelUnit model = new ModelUnit(null, module);
    Set<String> operators = new HashSet<>();
    model.accept(new VoidVisitorAdapter<Void>() {
      @Override
      public void visit(UnaryFormula n, Void arg) {
        if (n.getOp().getGroup() == UnaryFormula.UnaryOp.Group.TEMPORAL) {
          operators.add(n.getOp().getLabel());
        }
        super.visit(n, arg);
      }

      @Override
      public void visit(BinaryFormula n, Void arg) {
        if (n.getOp().getGroup() == BinaryFormula.BinaryOp.Group.TEMPORAL) {
          operators.add(n.getOp().toString().trim());
        }
        super.visit(n, arg);
      }
    }, null);
    assertEquals(10, operators.size());
    assertEquals(11, model.getPredDeclList().size());
    assertEquals(1, model.getFactDeclList().size());
    assertEquals(1, model.getAssertDeclList().size());
    String printed = model.accept(new PrettyStringVisitor(), null);
    assertEquals(printed, print(parse(printed)));
    ModelUnit clone = (ModelUnit) model.accept(new CloneVisitor(), null);
    assertEquals(printed, clone.accept(new PrettyStringVisitor(), null));
    assertEquals(2, parse(printed).getAllCommands().size());
  }

  @Test
  public void nestedTemporalFormulasPreservePrecedenceAndOperandOrder() throws Err {
    String[] formulas = {
        "always eventually (some A)",
        "not (before (some A))",
        "((some A) until (some B)) releases (some A)",
        "(some A) until ((some B) releases (some A))",
        "((some A) since (some B)) triggered (some A)",
        "(some A) since ((some B) triggered (some A))",
        "all a : A | always (a in A implies eventually some B)",
        "let p = some A | historically (p or once (some B))",
        "some A implies after (some B) else before (some B)"
    };
    for (String formula : formulas) {
      String source = "sig A {} sig B {} pred sample { " + formula + " } run sample";
      String printed = print(parse(source));
      assertEquals(formula, printed, print(parse(printed)));
    }
  }

  @Test
  public void commandTraceBoundsSurvivePrinting() throws Err {
    String[] commands = {
        "run sample", "run sample for 4 steps", "run sample for 2..4 steps",
        "run sample for 3 but 1..4 steps expect 1",
        "run sample for 3 but 4 Int, exactly 2 A, 2..5 steps",
        "run sample for 3 but 1.. steps"
    };
    for (String command : commands) {
      CompModule original = parse("sig A {} pred sample { always some A } " + command);
      CompModule reparsed = parse(print(original));
      Command before = original.getAllCommands().get(0);
      Command after = reparsed.getAllCommands().get(0);
      assertEquals(command, before.minprefix, after.minprefix);
      assertEquals(command, before.maxprefix, after.maxprefix);
      assertEquals(command, before.overall, after.overall);
      assertEquals(command, before.bitwidth, after.bitwidth);
      assertEquals(command, before.expects, after.expects);
      assertEquals(command, before.scope.toString(), after.scope.toString());
    }
  }

  @Test
  public void implicitDefaultCommandStillTargetsItsGeneratedPredicate() throws Err {
    String printed = print(parse("sig A {} pred sample { always some A }"));
    assertTrue(printed.contains("run __Default"));
    assertEquals(printed, print(parse(printed)));
  }

  @Test
  public void temporalNodesRetainAlloyNodeMappings() throws Err {
    CompModule module = parse("sig A {} sig B {} pred sample { always ((some A) until"
        + " (once (some B))) } assert stable { historically some A }");
    ModelUnit model = new ModelUnit(new MappingRoot(), module);
    assertSame(model.getAssertDeclList().get(0),
        model.getNodeMap().findDst(module.getAllAssertions().get(0)));
    model.accept(new VoidVisitorAdapter<Void>() {
      @Override
      public void visit(UnaryFormula n, Void arg) {
        assertNotNull(n.getNodeMap().findSrc(n));
        assertSame(n, n.getNodeMap().findDst(n.getNodeMap().findSrc(n)));
        super.visit(n, arg);
      }

      @Override
      public void visit(BinaryFormula n, Void arg) {
        assertNotNull(n.getNodeMap().findSrc(n));
        assertSame(n, n.getNodeMap().findDst(n.getNodeMap().findSrc(n)));
        super.visit(n, arg);
      }
    }, null);
  }

  @Test
  public void nativeMiniSatStillSolvesAndProverStillHighlightsUnsatCore() throws Err {
    Opt standard = new Opt("", "", 3);
    CompModule sat = parse("sig A {} pred sample { some A } run sample for 3");
    assertTrue(TranslateAlloyToKodkod.execute_command(A4Reporter.NOP,
        sat.getAllReachableSigs(), sat.getAllCommands().get(0), standard.getOptions())
        .satisfiable());

    CompModule unsat = parse("sig A {} fact nonempty { some A } fact empty { no A } "
        + "pred sample {} run sample for 3");
    ModelUnit model = new ModelUnit(new MappingRoot(), unsat);
    Opt prover = new Opt("", "", 3, "mini-sat-unsat-core");
    assertTrue(prover.getOptions().solver.prover());
    A4Solution solution = TranslateAlloyToKodkod.execute_command(A4Reporter.NOP,
        unsat.getAllReachableSigs(), unsat.getAllCommands().get(0), prover.getOptions());
    assertFalse(solution.satisfiable());
    Collection<Node> highlighted = UnsatAnalyzer.findHighlightedNodes(model.getNodeMap(), solution);
    assertFalse("The source-span adapter must retain unsat-core nodes", highlighted.isEmpty());
    assertTrue(highlighted.stream().allMatch(n -> model.getNodeMap().getD2S().containsKey(n)));
  }

  @Test
  public void mutableDeclarationsRetainVarWhenPrinted() throws Err {
    String[] sources = {
        "var sig A {} pred sample { always some A } run sample",
        "sig A { var link : set A } pred sample { always some link } run sample"
    };
    for (String source : sources) {
      CompModule before = parse(source);
      String printed = print(before);
      assertTrue(printed.contains("var "));
      CompModule after = parse(printed);
      assertEquals(before.getAllSigs().get(0).isVariable != null,
          after.getAllSigs().get(0).isVariable != null);
      assertEquals(printed, print(after));
    }
  }

  private static final class MappingRoot extends Node {
    private MappingRoot() {
      super(null, new NodeMap());
    }

    @Override
    public <R, A> R accept(GenericVisitor<R, A> visitor, A arg) {
      return null;
    }

    @Override
    public <A> void accept(VoidVisitor<A> visitor, A arg) {}
  }
}
