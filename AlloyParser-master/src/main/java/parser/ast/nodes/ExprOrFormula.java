package parser.ast.nodes;

import edu.mit.csail.sdg.ast.Expr;
import edu.mit.csail.sdg.ast.ExprBinary;
import edu.mit.csail.sdg.ast.ExprCall;
import edu.mit.csail.sdg.ast.ExprConstant;
import edu.mit.csail.sdg.ast.ExprITE;
import edu.mit.csail.sdg.ast.ExprLet;
import edu.mit.csail.sdg.ast.ExprList;
import edu.mit.csail.sdg.ast.ExprQt;
import edu.mit.csail.sdg.ast.ExprUnary;
import edu.mit.csail.sdg.ast.ExprVar;
import edu.mit.csail.sdg.ast.Sig;
import edu.mit.csail.sdg.ast.Type;
import parser.ast.visitor.GenericVisitor;
import parser.ast.visitor.VoidVisitor;
import parser.exception.UnsupportedOptionException;

public abstract class ExprOrFormula extends Node {

  private static final long serialVersionUID = 3637832146383221959L;
  protected transient Type type;

  public ExprOrFormula(Node parent, Type type) {
    super(parent);
    this.type = type;
  }

  public ExprOrFormula(Node parent) {
    super(parent);
  }

  public static ExprOrFormula buildExpression(Node parent, Expr expr) {
    if (expr instanceof ExprUnary) {
      ExprUnary unaryExpr = (ExprUnary) expr;
      switch (unaryExpr.op) {
        case NOT:
        case LONE:
        case ONE:
        case SOME:
        case NO:
        case ALWAYS:
        case EVENTUALLY:
        case AFTER:
        case BEFORE:
        case HISTORICALLY:
        case ONCE:
          return new UnaryFormula(parent, unaryExpr);
        case CAST2INT:
        case CAST2SIGINT:
        case NOOP:
          return buildExpression(parent, unaryExpr.sub);
        default:
          return new UnaryExpr(parent, unaryExpr);
      }
    } else if (expr instanceof ExprBinary) {
      ExprBinary binaryExpr = (ExprBinary) expr;
      switch (binaryExpr.op) {
        case EQUALS:
        case NOT_EQUALS:
        case IMPLIES:
        case IFF:
        case LT:
        case LTE:
        case GT:
        case GTE:
        case NOT_LT:
        case NOT_LTE:
        case NOT_GT:
        case NOT_GTE:
        case IN:
        case NOT_IN:
        case AND:
        case OR:
        case UNTIL:
        case RELEASES:
        case SINCE:
        case TRIGGERED:
          return new BinaryFormula(parent, binaryExpr);
        default:
          return new BinaryExpr(parent, binaryExpr);
      }
    } else if (expr instanceof Sig) {
      return new SigExpr(parent, (Sig) expr);
    } else if (expr instanceof Sig.Field) {
      return new FieldExpr(parent, (Sig.Field) expr);
    } else if (expr instanceof ExprList) {
      ExprList listExpr = (ExprList) expr;
      switch (listExpr.op) {
        case AND:
        case OR:
          return new ListFormula(parent, listExpr);
        default:
          return new ListExpr(parent, listExpr);
      }
    } else if (expr instanceof ExprCall) {
      ExprCall exprCall = (ExprCall) expr;
      if (exprCall.fun.isPred) {
        return new CallFormula(parent, exprCall);
      }
      return new CallExpr(parent, exprCall);
    } else if (expr instanceof ExprVar) {
      return new VarExpr(parent, (ExprVar) expr);
    } else if (expr instanceof ExprQt) {
      ExprQt qtExpr = (ExprQt) expr;
      switch (qtExpr.op) {
        case SUM:
        case COMPREHENSION:
          return new QtExpr(parent, qtExpr);
        default:
          return new QtFormula(parent, qtExpr);
      }
    } else if (expr instanceof ExprITE) {
      ExprITE ite = (ExprITE) expr;
      if (ite.type().is_bool) {
        return new ITEFormula(parent, ite);
      }
      return new ITEExpr(parent, ite);
    } else if (expr instanceof ExprLet) {
      return new LetExpr(parent, (ExprLet) expr);
    } else if (expr instanceof ExprConstant) {
      return new ConstExpr(parent, (ExprConstant) expr);
    } else {
      throw new UnsupportedOptionException("Unsupported expression type " + expr.getClass());
    }
  }

  public Type getType() {
    return type;
  }

  public void setType(Type type) {
    this.type = type;
  }

  @Override
  public <R, A> R accept(GenericVisitor<R, A> v, A arg) {
    return v.visit(this, arg);
  }

  @Override
  public <A> void accept(VoidVisitor<A> v, A arg) {
    v.visit(this, arg);
  }
}
