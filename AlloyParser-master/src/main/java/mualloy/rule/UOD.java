package mualloy.rule;

import mualloy.util.MInfo;
import parser.ast.nodes.ModelUnit;
import parser.ast.nodes.UnaryExpr;
import parser.ast.nodes.UnaryFormula;
import parser.etc.MutationData;
import parser.opt.Opt;
import parser.util.AlloyUtil;

/** Unary Operator Deletion. */
public class UOD {
  /** Delete closure or transpose, retaining the existing eligibility rules. */
  public static MutationData mutate(UnaryExpr expression, ModelUnit model, Opt opt, MInfo info) {
    if (info.getType() == MInfo.MType.IGNORE) return null;
    UnaryExpr.UnaryOp op = expression.getOp();
    if (op.getGroup() == UnaryExpr.UnaryOp.Group.CLOSURE
        || (op.getGroup() == UnaryExpr.UnaryOp.Group.TRANSPOSE
            && AlloyUtil.isHomogeneous(expression.getType()))) {
      return UnaryMutation.evaluate(expression, expression.getSub(), model, opt, info);
    }
    return null;
  }

  /** Delete Boolean negation. */
  public static MutationData mutate(UnaryFormula formula, ModelUnit model, Opt opt, MInfo info) {
    if (info.getType() == MInfo.MType.IGNORE || formula.getOp() != UnaryFormula.UnaryOp.NOT) {
      return null;
    }
    return UnaryMutation.evaluate(formula, formula.getSub(), model, opt, info);
  }
}
