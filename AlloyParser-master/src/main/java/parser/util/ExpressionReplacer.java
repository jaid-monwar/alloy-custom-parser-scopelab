package parser.util;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.function.Consumer;
import parser.ast.nodes.BinaryExprOrFormula;
import parser.ast.nodes.Body;
import parser.ast.nodes.Call;
import parser.ast.nodes.ExprOrFormula;
import parser.ast.nodes.Function;
import parser.ast.nodes.ITEExprOrFormula;
import parser.ast.nodes.LetExpr;
import parser.ast.nodes.ListExprOrFormula;
import parser.ast.nodes.Node;
import parser.ast.nodes.RelDecl;
import parser.ast.nodes.SigDecl;
import parser.ast.nodes.UnaryExprOrFormula;

/** Temporarily replace a real expression edge, without adding an identity wrapper. */
public final class ExpressionReplacer implements AutoCloseable {
  private final ExprOrFormula original;
  private final Node parent;
  private final Consumer<ExprOrFormula> slot;
  private final List<Node> children;
  private final Map<Node, Node> previousParents = new IdentityHashMap<>();
  private boolean closed;

  private ExpressionReplacer(ExprOrFormula original, ExprOrFormula replacement) {
    this.original = Objects.requireNonNull(original, "original");
    Objects.requireNonNull(replacement, "replacement");
    this.parent = Objects.requireNonNull(original.getParent(), "Expression has no parent");
    this.slot = findSlot(parent, original);
    this.children = new ArrayList<>(parent.getChildren());
    remember(original);
    remember(replacement);
    // Insertion adopts its operand; deletion promotes an existing operand.
    for (Node child : replacement.getChildren()) remember(child);
    slot.accept(replacement);
    parent.getChildren().clear();
    for (Node child : children) {
      parent.getChildren().add(child == original ? replacement : child);
    }
    replacement.setParent(parent);
    for (Node child : replacement.getChildren()) child.setParent(replacement);
  }

  public static ExpressionReplacer replace(ExprOrFormula original, ExprOrFormula replacement) {
    return new ExpressionReplacer(original, replacement);
  }

  private void remember(Node node) {
    previousParents.putIfAbsent(node, node.getParent());
  }

  /** Restore the exact original edge, child order, and moved parent links, even after an error. */
  @Override
  public void close() {
    if (closed) return;
    slot.accept(original);
    parent.getChildren().clear();
    parent.getChildren().addAll(children);
    previousParents.forEach(Node::setParent);
    closed = true;
  }

  private static Consumer<ExprOrFormula> listSlot(List<ExprOrFormula> list, ExprOrFormula old) {
    for (int i = 0; i < list.size(); i++) {
      if (list.get(i) == old) {
        final int index = i;
        return replacement -> list.set(index, replacement);
      }
    }
    return null;
  }

  private static Consumer<ExprOrFormula> findSlot(Node parent, ExprOrFormula old) {
    if (parent instanceof Body && ((Body) parent).getBodyExpr() == old) {
      return ((Body) parent)::setBodyExpr;
    }
    if (parent instanceof UnaryExprOrFormula && ((UnaryExprOrFormula) parent).getSub() == old) {
      return ((UnaryExprOrFormula) parent)::setSub;
    }
    if (parent instanceof BinaryExprOrFormula) {
      BinaryExprOrFormula binary = (BinaryExprOrFormula) parent;
      if (binary.getLeft() == old) return binary::setLeft;
      if (binary.getRight() == old) return binary::setRight;
    }
    if (parent instanceof ListExprOrFormula) {
      Consumer<ExprOrFormula> slot = listSlot(((ListExprOrFormula) parent).getArguments(), old);
      if (slot != null) return slot;
    }
    if (parent instanceof Call) {
      Consumer<ExprOrFormula> slot = listSlot(((Call) parent).getArguments(), old);
      if (slot != null) return slot;
    }
    if (parent instanceof ITEExprOrFormula) {
      ITEExprOrFormula ite = (ITEExprOrFormula) parent;
      if (ite.getCondition() == old) return ite::setCondition;
      if (ite.getThenClause() == old) return ite::setThenClause;
      if (ite.getElseClause() == old) return ite::setElseClause;
    }
    if (parent instanceof LetExpr) {
      LetExpr let = (LetExpr) parent;
      if (let.getVar() == old) return let::setVar;
      if (let.getBound() == old) return let::setBound;
    }
    if (parent instanceof RelDecl) {
      RelDecl declaration = (RelDecl) parent;
      if (declaration.getExpr() == old) return declaration::setExpr;
      Consumer<ExprOrFormula> slot = listSlot(declaration.getVariables(), old);
      if (slot != null) return slot;
    }
    if (parent instanceof SigDecl && ((SigDecl) parent).getSigFact() == old) {
      return ((SigDecl) parent)::setSigFact;
    }
    if (parent instanceof Function && ((Function) parent).getReturnType() == old) {
      return ((Function) parent)::setReturnType;
    }
    throw new IllegalArgumentException("Expression is not a direct child of "
        + parent.getClass().getSimpleName());
  }
}
