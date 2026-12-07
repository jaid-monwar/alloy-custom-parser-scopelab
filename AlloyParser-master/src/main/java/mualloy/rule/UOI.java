package mualloy.rule;

import edu.mit.csail.sdg.ast.Type;
import java.util.ArrayList;
import java.util.List;
import mualloy.util.MInfo;
import parser.ast.nodes.ExprOrFormula;
import parser.ast.nodes.ModelUnit;
import parser.ast.nodes.UnaryExpr;
import parser.etc.MutationData;
import parser.opt.Opt;
import parser.util.AlloyUtil;

/** Unary Operator Insertion. */
public class UOI {
  /** Insert reflexive/transitive closure or transpose on a homogeneous binary relation. */
  public static List<MutationData> mutate(ExprOrFormula expression, ModelUnit model, Opt opt,
      MInfo info) {
    List<MutationData> result = new ArrayList<>();
    if (info.getType() == MInfo.MType.IGNORE || !AlloyUtil.isHomogeneous(expression.getType())) {
      return result;
    }
    for (UnaryExpr.UnaryOp op : UnaryExpr.UnaryOp.values()) {
      if (op.getGroup() != UnaryExpr.UnaryOp.Group.CLOSURE
          && op.getGroup() != UnaryExpr.UnaryOp.Group.TRANSPOSE) continue;
      if (expression instanceof UnaryExpr && op == ((UnaryExpr) expression).getOp()) continue;
      Type type = op == UnaryExpr.UnaryOp.TRANSPOSE
          ? expression.getType().transpose() : expression.getType();
      UnaryExpr inserted = new UnaryExpr(expression.getParent(), type, expression, op);
      MutationData mutation = UnaryMutation.evaluate(expression, inserted, model, opt, info);
      if (mutation != null) result.add(mutation);
    }
    return result;
  }
}
