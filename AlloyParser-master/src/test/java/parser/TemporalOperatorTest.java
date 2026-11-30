package parser;

import static org.junit.Assert.*;

import edu.mit.csail.sdg.alloy4.A4Reporter;
import edu.mit.csail.sdg.alloy4.Err;
import edu.mit.csail.sdg.ast.Command;
import edu.mit.csail.sdg.parser.CompModule;
import edu.mit.csail.sdg.parser.CompUtil;
import edu.mit.csail.sdg.translator.A4Options;
import edu.mit.csail.sdg.translator.TranslateAlloyToKodkod;
import java.util.Arrays;
import java.util.Collection;
import kodkod.engine.satlab.SATFactory;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.junit.runners.Parameterized;
import parser.ast.nodes.BinaryFormula;
import parser.ast.nodes.ExprOrFormula;
import parser.ast.nodes.Node;
import parser.ast.nodes.UnaryFormula;
import parser.ast.visitor.CloneVisitor;
import parser.ast.visitor.PrettyStringVisitor;
import parser.ast.visitor.VoidVisitorAdapter;

@RunWith(Parameterized.class)
public class TemporalOperatorTest {
  @Parameterized.Parameters(name = "{0}")
  public static Collection<Object[]> operators() {
    return Arrays.asList(new Object[][] {
        {"always", true}, {"eventually", true}, {"after", true},
        {"before", true}, {"historically", true}, {"once", true},
        {"until", false}, {"releases", false}, {"since", false}, {"triggered", false}
    });
  }

  private final String operator;
  private final boolean unary;

  public TemporalOperatorTest(String operator, boolean unary) {
    this.operator = operator;
    this.unary = unary;
  }

  private String formula() {
    return unary ? operator + " (some A)" : "(some A) " + operator + " (some B)";
  }

  private ExprOrFormula convert(String formula) throws Err {
    CompModule module = CompUtil.parseEverything_fromString(A4Reporter.NOP,
        "var sig A {} var sig B {} pred sample { " + formula + " }");
    return ExprOrFormula.buildExpression(null, module.getAllFunc().get(0).getBody());
  }

  @Test
  public void preservesOperatorTypeOperandsAndParentLinks() throws Err {
    ExprOrFormula expression = convert(formula());
    assertTrue(expression.getType().is_bool);
    if (unary) {
      assertTrue(expression instanceof UnaryFormula);
      UnaryFormula temporal = (UnaryFormula) expression;
      assertEquals(operator.toUpperCase(), temporal.getOp().name());
      assertEquals(UnaryFormula.UnaryOp.Group.TEMPORAL, temporal.getOp().getGroup());
      assertEquals("(some A)", temporal.getSub().accept(new PrettyStringVisitor(), null));
      assertSame(temporal, temporal.getSub().getParent());
      assertEquals(Arrays.asList(temporal.getSub()), temporal.getChildren());
    } else {
      assertTrue(expression instanceof BinaryFormula);
      BinaryFormula temporal = (BinaryFormula) expression;
      assertEquals(operator.toUpperCase(), temporal.getOp().name());
      assertEquals(BinaryFormula.BinaryOp.Group.TEMPORAL, temporal.getOp().getGroup());
      assertFalse(temporal.getOp().isCommutative());
      assertEquals("(some A)", temporal.getLeft().accept(new PrettyStringVisitor(), null));
      assertEquals("(some B)", temporal.getRight().accept(new PrettyStringVisitor(), null));
      assertSame(temporal, temporal.getLeft().getParent());
      assertSame(temporal, temporal.getRight().getParent());
      assertEquals(Arrays.asList(temporal.getLeft(), temporal.getRight()), temporal.getChildren());
    }
  }

  @Test
  public void printsReparsesAndClonesWithoutChangingStructure() throws Err {
    ExprOrFormula original = convert(formula());
    ExprOrFormula clone = (ExprOrFormula) original.accept(new CloneVisitor(), null);
    assertNotSame(original, clone);
    String printed = original.accept(new PrettyStringVisitor(), null);
    String expected = unary ? "(" + operator + " (some A))"
        : "((some A) " + operator + " (some B))";
    assertEquals(expected, printed);
    assertEquals(printed, clone.accept(new PrettyStringVisitor(), null));
    assertEquals(printed, convert(printed).accept(new PrettyStringVisitor(), null));
    if (unary) {
      assertNotSame(((UnaryFormula) original).getSub(), ((UnaryFormula) clone).getSub());
      assertSame(clone, ((UnaryFormula) clone).getSub().getParent());
    } else {
      assertNotSame(((BinaryFormula) original).getLeft(), ((BinaryFormula) clone).getLeft());
      assertNotSame(((BinaryFormula) original).getRight(), ((BinaryFormula) clone).getRight());
      assertSame(clone, ((BinaryFormula) clone).getLeft().getParent());
      assertSame(clone, ((BinaryFormula) clone).getRight().getParent());
    }
  }

  @Test
  public void visitorsReachTemporalOperands() throws Err {
    int[] someCount = {0};
    convert(formula()).accept(new VoidVisitorAdapter<Void>() {
      @Override
      public void visit(UnaryFormula node, Void arg) {
        if (node.getOp() == UnaryFormula.UnaryOp.SOME) {
          someCount[0]++;
        }
        super.visit(node, arg);
      }
    }, null);
    assertEquals(unary ? 1 : 2, someCount[0]);
  }

  @Test
  public void printedAndClonedFormulasHaveTheSameMeaningOnMutableTraces() throws Err {
    // Keep Alloy's mutable declarations as context. This test verifies temporal
    // expressions independently of the separate mutable-declaration AST feature.
    ExprOrFormula original = convert(formula());
    Node clone = (Node) original.accept(new CloneVisitor(), null);
    String printed = original.accept(new PrettyStringVisitor(), null);
    String cloned = clone.accept(new PrettyStringVisitor(), null);
    String source = "var sig A {} var sig B {}\n"
        + "assert preserved { always (((" + formula() + ") iff (" + printed + "))"
        + " and ((" + formula() + ") iff (" + cloned + "))) }\n"
        + "check preserved for 2 but 1..4 steps";
    CompModule module = CompUtil.parseEverything_fromString(A4Reporter.NOP, source);
    A4Options options = new A4Options();
    options.solver = SATFactory.get("sat4j");
    Command command = module.getAllCommands().get(0);
    assertFalse("Printing changed the meaning of " + operator,
        TranslateAlloyToKodkod.execute_command(A4Reporter.NOP,
            module.getAllReachableSigs(), command, options).satisfiable());
  }

  @Test
  public void rejectsRelationalOperands() throws Err {
    try {
      convert(unary ? operator + " A" : "A " + operator + " B");
      fail("Temporal operators require Boolean formulas");
    } catch (edu.mit.csail.sdg.alloy4.ErrorType expected) {
      // Type checking remains the responsibility of Alloy's parser.
    }
  }
}
