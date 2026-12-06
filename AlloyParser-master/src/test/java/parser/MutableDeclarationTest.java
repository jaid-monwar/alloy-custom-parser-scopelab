package parser;

import static org.junit.Assert.*;

import edu.mit.csail.sdg.alloy4.A4Reporter;
import edu.mit.csail.sdg.ast.Decl;
import edu.mit.csail.sdg.ast.Sig;
import edu.mit.csail.sdg.parser.CompModule;
import edu.mit.csail.sdg.parser.CompUtil;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.util.Arrays;
import java.util.Collection;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.junit.runners.Parameterized;
import parser.ast.nodes.FieldDecl;
import parser.ast.nodes.ModelUnit;
import parser.ast.nodes.SigDecl;
import parser.ast.visitor.CloneVisitor;
import parser.ast.visitor.PrettyStringVisitor;

@RunWith(Parameterized.class)
public class MutableDeclarationTest {
  @Parameterized.Parameters(name = "{0}")
  public static Collection<Object[]> declarations() {
    return Arrays.asList(new Object[][] {
        {"static signature", "sig A {}"},
        {"mutable signature", "var sig A {}"},
        {"grouped signatures", "var sig A, B {}"},
        {"lone", "var lone sig A {}"},
        {"one", "var one sig A {}"},
        {"some", "var some sig A {}"},
        {"abstract", "var abstract sig A {} var sig B extends A {}"},
        {"extends", "sig A {} var sig B extends A {}"},
        {"subset", "sig A {} var sig B in A {}"},
        {"multiple subset parents", "sig A {} sig B {} var sig C in A + B {}"},
        {"static child of mutable parent", "var sig A {} sig B in A {}"},
        {"static field", "sig A { link: set A }"},
        {"mutable field", "sig A { var link: lone A }"},
        {"mutable owner and static field", "var sig A { link: set A }"},
        {"mutable owner and field", "var sig A { var link: set A }"},
        {"mixed fields", "sig A { fixed: set A, var changing: lone A }"},
        {"grouped fields", "sig A { var left, right: set A }"},
        {"disjoint field names", "sig A { var disj left, right: set A }"},
        {"disjoint field values", "sig A { var link: disj set A }"},
        {"both disjoint markers", "sig A { var disj left, right: disj set A }"},
        {"higher arity field", "sig A { var relation: A -> lone A }"},
        {"signature fact", "sig A { var link: set A } { always link' in A }"},
        {"parameters and bound variables", "sig A {} pred p[x: A] { all y: A | y in A }"}
    });
  }

  private final String source;

  public MutableDeclarationTest(String name, String source) {
    this.source = source;
  }

  private CompModule parse(String text) throws Exception {
    return CompUtil.parseEverything_fromString(A4Reporter.NOP, text);
  }

  private String print(ModelUnit model) {
    return model.accept(new PrettyStringVisitor(), null);
  }

  private void assertDeclarations(CompModule alloy, ModelUnit custom) {
    assertEquals(alloy.getAllSigs().size(), custom.getSigDeclList().size());
    for (int i = 0; i < custom.getSigDeclList().size(); i++) {
      Sig original = alloy.getAllSigs().get(i);
      SigDecl converted = custom.getSigDeclList().get(i);
      assertEquals(original.isVariable != null, converted.isMutable());
      assertEquals(original.isAbstract != null, converted.isAbstract());
      assertEquals(original.getFieldDecls().size(), converted.getFieldList().size());
      for (int j = 0; j < converted.getFieldList().size(); j++) {
        Decl declaration = original.getFieldDecls().get(j);
        FieldDecl field = converted.getFieldList().get(j);
        assertEquals(declaration.isVar != null, field.isMutable());
        assertEquals(declaration.disjoint != null, field.isDisjoint());
        assertEquals(declaration.disjoint2 != null, field.isDisjointExpr());
        assertEquals(declaration.names.size(), field.getVariables().size());
      }
    }
  }

  @Test
  public void preservesDeclarationAttributesThroughPrintingAndReparsing() throws Exception {
    CompModule original = parse(source);
    ModelUnit model = new ModelUnit(null, original);
    assertDeclarations(original, model);
    String printed = print(model);
    CompModule reparsedAlloy = parse(printed);
    ModelUnit reparsed = new ModelUnit(null, reparsedAlloy);
    assertDeclarations(original, reparsed);
    assertEquals(printed, print(reparsed));
    // Different subset parents must survive, rather than only retaining the first.
    for (int i = 0; i < original.getAllSigs().size(); i++) {
      Sig signature = original.getAllSigs().get(i);
      if (signature instanceof Sig.SubsetSig) {
        Sig.SubsetSig copy = (Sig.SubsetSig) reparsedAlloy.getAllSigs().get(i);
        assertEquals(((Sig.SubsetSig) signature).parents.toString(), copy.parents.toString());
      }
    }
  }

  @Test
  public void clonedDeclarationsKeepAttributesAndAreIndependent() throws Exception {
    CompModule original = parse(source);
    ModelUnit model = new ModelUnit(null, original);
    String before = print(model);
    ModelUnit clone = (ModelUnit) model.accept(new CloneVisitor(), null);
    assertDeclarations(original, clone);
    assertEquals(before, print(clone));
    for (int i = 0; i < model.getSigDeclList().size(); i++) {
      SigDecl oldSig = model.getSigDeclList().get(i);
      SigDecl newSig = clone.getSigDeclList().get(i);
      assertNotSame(oldSig, newSig);
      newSig.setMutable(!newSig.isMutable());
      for (int j = 0; j < oldSig.getFieldList().size(); j++) {
        FieldDecl oldField = oldSig.getFieldList().get(j);
        FieldDecl newField = newSig.getFieldList().get(j);
        assertNotSame(oldField, newField);
        newField.setMutable(!newField.isMutable());
        newField.setDisjointExpr(!newField.isDisjointExpr());
      }
    }
    assertEquals(before, print(model));
  }

  @Test
  public void declarationAttributesSurviveSerialization() throws Exception {
    CompModule original = parse(source);
    ModelUnit model = new ModelUnit(null, original);
    ByteArrayOutputStream bytes = new ByteArrayOutputStream();
    try (ObjectOutputStream stream = new ObjectOutputStream(bytes)) {
      stream.writeObject(model);
    }
    ModelUnit restored;
    try (ObjectInputStream stream = new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
      restored = (ModelUnit) stream.readObject();
    }
    assertDeclarations(original, restored);
    assertEquals(print(model), print(restored));
  }
}
