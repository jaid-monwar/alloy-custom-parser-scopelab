package parser.ast.nodes;


import edu.mit.csail.sdg.ast.Command;
import edu.mit.csail.sdg.ast.CommandScope;
import edu.mit.csail.sdg.ast.ExprVar;
import edu.mit.csail.sdg.alloy4.Pos;
import parser.util.StringUtil;

public abstract class Cmd extends Node {

  private static final long serialVersionUID = -2584982673858619932L;
  protected String name;
  protected String scopeAsString;
  protected int expect;

  public Cmd(Node parent, Command cmd) {
    super(parent);
    addToNodeMap(cmd, this);
    this.name = cmd.nameExpr instanceof ExprVar
        ? StringUtil.ignoreLeadingThis(((ExprVar) cmd.nameExpr).label) : cmd.label;
    if (cmd.pos.equals(Pos.UNKNOWN) && cmd.label.equals("Default")) {
      this.name = "$$Default";
    }
    this.scopeAsString = createConstValue(cmd);
    this.expect = cmd.expects;
  }

  public Cmd(Node parent) {
    super(parent);
  }

  /**
   * Same as edu.mit.csail.sdg.alloy4compiler.ast.Command toString(), except that we print run/check
   * instead of Run/Check.
   */
  private String createConstValue(Command cmd) {
    if (cmd.parent != null) {
      Command p = cmd.parent;
      while (p.parent != null) {
        p = p.parent;
      }
      return p.toString();
    }
    boolean first = true;
    boolean hasTraceScope = cmd.minprefix >= 0 || cmd.maxprefix >= 0;
    StringBuilder sb = new StringBuilder();
    if (cmd.overall >= 0 && (cmd.bitwidth >= 0 || cmd.maxseq >= 0 || cmd.scope.size() > 0
        || hasTraceScope)) {
      sb.append(" for ").append(cmd.overall).append(" but");
    } else if (cmd.overall >= 0) {
      sb.append(" for ").append(cmd.overall);
    } else if (cmd.bitwidth >= 0 || cmd.maxseq >= 0 || cmd.scope.size() > 0 || hasTraceScope) {
      sb.append(" for");
    }
    if (cmd.bitwidth >= 0) {
      sb.append(" ").append(cmd.bitwidth).append(" int");
      first = false;
    }
    if (cmd.maxseq >= 0) {
      sb.append(first ? " " : ", ").append(cmd.maxseq).append(" seq");
      first = false;
    }
    for (CommandScope e : cmd.scope) {
      sb.append(first ? " " : ", ").append(e);
      first = false;
    }
    if (hasTraceScope) {
      sb.append(first ? " " : ", ");
      if (cmd.minprefix >= 0) {
        sb.append(cmd.minprefix).append("..");
      }
      if (cmd.maxprefix >= 0 && cmd.maxprefix != Integer.MAX_VALUE) {
        sb.append(cmd.maxprefix);
      }
      sb.append(" steps");
    }
    if (cmd.expects >= 0) {
      sb.append(" expect ").append(cmd.expects);
    }
    return sb.toString();
  }

  public String getName() {
    return name;
  }

  public void setName(String name) {
    this.name = name;
  }

  public String getScopeAsString() {
    return scopeAsString;
  }

  public void setScopeAsString(String scopeAsString) {
    this.scopeAsString = scopeAsString;
  }

  public int getExpect() {
    return expect;
  }

  public void setExpect(int expect) {
    this.expect = expect;
  }
}
