module mutable_declarations

sig Node {
  var link: set Node
}

var sig Active in Node {}

pred changes {
  no Active and after some Active
  no link and some link'
}

run changes for 2 but 2 steps
