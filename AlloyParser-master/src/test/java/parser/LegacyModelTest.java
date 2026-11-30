package parser;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import edu.mit.csail.sdg.alloy4.A4Reporter;
import edu.mit.csail.sdg.alloy4.ErrorSyntax;
import edu.mit.csail.sdg.parser.CompModule;
import edu.mit.csail.sdg.parser.CompUtil;
import java.util.Arrays;
import java.util.Collection;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.junit.runners.Parameterized;
import parser.ast.nodes.ModelUnit;
import parser.ast.visitor.PrettyStringVisitor;

@RunWith(Parameterized.class)
public class LegacyModelTest {
  @Parameterized.Parameters(name = "{0}")
  public static Collection<Object[]> models() {
    return Arrays.asList(new Object[][] {
        {"addr"}, {"arr"}, {"balancedBST"}, {"bempl"}, {"binaryTree"}, {"cd"},
        {"ctree"}, {"dijkstra"}, {"dll"}, {"farmer"}, {"fsm"}, {"fullTree"},
        {"grade"}, {"handshake"}, {"nqueens"}, {"other"}, {"sll"}, {"student"}
    });
  }

  private final String name;

  public LegacyModelTest(String name) {
    this.name = name;
  }

  @Test
  public void legacyModelCompatibility() throws Exception {
    // These two historical fixtures declare identifiers containing apostrophes
    // (s', from', to'). Alloy 6 reserves apostrophes for the prime operator.
    // Preserve the research corpus and make that migration boundary explicit.
    if (name.equals("dijkstra") || name.equals("farmer")) {
      try {
        CompUtil.parseEverything_fromFile(A4Reporter.NOP, null,
            "experiments/models/" + name + ".als");
        fail("Alloy 6 should reject legacy apostrophe-containing identifiers");
      } catch (ErrorSyntax expected) {
        assertTrue(expected.pos.y > 0);
      }
      return;
    }
    CompModule original = CompUtil.parseEverything_fromFile(A4Reporter.NOP, null,
        "experiments/models/" + name + ".als");
    String printed = new ModelUnit(null, original).accept(new PrettyStringVisitor(), null);
    CompModule reparsed = CompUtil.parseEverything_fromString(A4Reporter.NOP, printed);
    assertEquals(printed, new ModelUnit(null, reparsed).accept(new PrettyStringVisitor(), null));
  }
}
