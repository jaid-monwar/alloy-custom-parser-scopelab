package parser;

import edu.mit.csail.sdg.alloy4.A4Reporter;
import edu.mit.csail.sdg.alloy4.Err;
import edu.mit.csail.sdg.parser.CompUtil;
import parser.ast.nodes.ModelUnit;
import parser.ast.visitor.PrettyStringVisitor;

/** Parse an Alloy model through the custom AST and print it as Alloy source. */
public final class PrettyPrintModel {
  private PrettyPrintModel() {}

  public static void main(String[] args) throws Err {
    if (args.length != 1) {
      throw new IllegalArgumentException("Usage: parser.PrettyPrintModel <model.als>");
    }
    ModelUnit model = new ModelUnit(null,
        CompUtil.parseEverything_fromFile(A4Reporter.NOP, null, args[0]));
    System.out.println(model.accept(new PrettyStringVisitor(), null));
  }
}
