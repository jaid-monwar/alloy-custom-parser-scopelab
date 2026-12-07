package mualloy.rule;

import mualloy.util.MInfo;
import mualloy.util.MutantEquivalenceChecker;
import parser.ast.nodes.ExprOrFormula;
import parser.ast.nodes.ModelUnit;
import parser.ast.nodes.Paragraph;
import parser.ast.nodes.PredOrFun;
import parser.ast.visitor.CloneVisitor;
import parser.etc.MutationData;
import parser.exception.UnsupportedOptionException;
import parser.opt.Opt;
import parser.util.AlloyUtil;
import parser.util.ExpressionReplacer;

/** Shared evaluation for inserting or deleting a unary operator on any expression edge. */
final class UnaryMutation {
  private UnaryMutation() {}

  static MutationData evaluate(ExprOrFormula original, ExprOrFormula replacement,
      ModelUnit model, Opt opt, MInfo info) {
    String path;
    String mutant;
    Paragraph mutatedParagraph;
    try (ExpressionReplacer change = ExpressionReplacer.replace(original, replacement)) {
      path = AlloyUtil.computeNodePathAsString(replacement, opt.getPSV());
      mutant = model.accept(opt.getPSV(), null);
      if (!AlloyUtil.isValidModel(mutant)) return null;
      switch (info.getType()) {
        case PRED:
        case FUN:
        case FACT:
        case ASSERT:
          mutatedParagraph = (Paragraph) info.getNode().accept(new CloneVisitor(), null);
          break;
        default:
          throw new UnsupportedOptionException("Unary mutation is not supported in " + info.getType());
      }
    }
    // Equivalence checking must see the restored original model and the copied mutant.
    String equivalent = mutatedParagraph instanceof PredOrFun
        ? MutantEquivalenceChecker.buildEquivModel(model, (PredOrFun) mutatedParagraph, opt.getScope())
        : MutantEquivalenceChecker.buildEquivModel(model, mutatedParagraph, opt.getScope());
    return MutationData.of(path, mutant,
        MutantEquivalenceChecker.checkEquivalenceAndGenerateTest(equivalent, info.getNode(), opt));
  }
}
