# Parser
this document talks about the rules about how to write the code for the parser.
The parser is in fact the most difficult and complex modules of this project.

It basically creates a tree structure that represents the order of operation.

## the rules
rules are simple. This rules are here because a standerd model is needed to
keep the consistency or else everyone will make a mess.

the rules are:
- an error must be emitted once. Because the parser is mostly recurive think carefully.
- an error always returns a `T_POISON` and it will be good to check for a `T_POISON` after calling a function.
- if you get a `T_POISON` from a function return it immidiately.
- after every error, you have to sync the parser. So, when emitting an error and returning `T_POISON`, call `self.sync()`
- there can be some special cases and all the special cases will be reported bellow along with their reasons of existing.

all this rules will be followed by everyone including me.
## Special Cases

### expect function
the expect function returns an error or `None`.

this function exists because there can be some I want now like,
after a `let` keyword we expect an identifier. we can let `self.expect` to genefate the error
for us or we can emit our custom error. So that's why this is special case.

