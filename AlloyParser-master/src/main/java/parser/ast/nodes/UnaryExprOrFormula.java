package parser.ast.nodes;


import edu.mit.csail.sdg.ast.ExprUnary;
import edu.mit.csail.sdg.ast.Type;

public abstract class UnaryExprOrFormula extends ExprOrFormula {

  private static final long serialVersionUID = -6971128717998342380L;
  protected ExprOrFormula sub;

  public UnaryExprOrFormula(Node parent, ExprUnary expr) {
    super(parent, expr.type());
    addToNodeMap(expr, this);
    this.sub = buildExpression(this, expr.sub);
    // Add children.
    children.add(sub);
  }

  public UnaryExprOrFormula(Node parent, Type type, ExprOrFormula sub) {
    super(parent, type);
    this.sub = sub;
    // Add children.
    if (sub != null) children.add(sub);
  }

  public UnaryExprOrFormula(Node parent) {
    super(parent);
  }

  public ExprOrFormula getSub() {
    return sub;
  }

  /** Update the operand and the direct-child list. */
  public void setSub(ExprOrFormula sub) {
    if (children != null) {
      children.remove(this.sub);
    }
    this.sub = sub;
    if (children != null && sub != null) {
      children.add(sub);
    }
  }
}
