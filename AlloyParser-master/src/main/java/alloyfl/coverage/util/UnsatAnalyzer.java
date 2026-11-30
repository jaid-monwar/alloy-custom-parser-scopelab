package alloyfl.coverage.util;

import edu.mit.csail.sdg.alloy4.Pair;
import edu.mit.csail.sdg.alloy4.Pos;
import edu.mit.csail.sdg.ast.Expr;
import edu.mit.csail.sdg.translator.A4Solution;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.Set;
import parser.ast.nodes.Node;
import parser.etc.NodeMap;

public class UnsatAnalyzer {
  public static Collection<Node> findHighlightedNodes(NodeMap nodeMap, A4Solution sol) {
    if (sol.satisfiable()) {
      throw new RuntimeException("Cannot find highlighted nodes from a satisfiable solution.");
    }
    Set<Node> highlightedNodes = new LinkedHashSet<>();
    Map<Object, Node> alloy2aparser = nodeMap.getS2D();
    // The bundled Alloy 5 fork exposed highLevelCoreNodes(). Standard Alloy 6
    // exposes source spans instead; resolve those against the existing node map.
    Pair<Set<Pos>, Set<Pos>> core = sol.highLevelCore();
    Set<Pos> positions = new LinkedHashSet<>(core.a);
    positions.addAll(core.b);
    alloy2aparser.forEach((alloyNode, parserNode) -> {
      if (alloyNode instanceof Expr && positions.contains(((Expr) alloyNode).span())) {
        highlightedNodes.add(parserNode);
      }
    });
//    printUnsatNodePos(sol);
    return highlightedNodes;
  }

  public static void printUnsatNodePos(A4Solution sol) {
    Pair<Set<Pos>, Set<Pos>> posPair = sol.highLevelCore();
    for (Pos pos : posPair.a) {
      System.out.println(pos);
    }
    for (Pos pos : posPair.b) {
      System.out.println(pos);
    }
  }
}
