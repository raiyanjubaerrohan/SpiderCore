# The Contract
This is the rulebook of how you should write code.

This is here beacuse if everyone follows the same rules then
others, who will later read your code, will understand your logics
so quickly. So, there is a set of rule to follow. And I promise I
will also follow them strictly.

you can add your own rules too. Just be sure that there is no other rules
about that same topic. this can cause collitions among people about obeying
the rules. If you want to overwrite the existing rules, I suggest to first
inform the person who originally created that.

## Lexer overview
The lexer is one of the main parts of this compiler. It extracs the
information from the pure stream of characters. It also helps us identify
which of them is a key, which is a identifier and which in literal.

The lexer init is like this, `Lexer(text, diagctx)`
here:
- text is the pure stream of characters
- diagctx is an instance of DiagContext of diagnostics.py

After initialization you have to call `lexer.lex()` to get the list of tokens.
lexer.lex returns `list[Token]` or `str` if there is an error.
In a certain, if it returned an *str* then it have to be `T_POISON` from utils.py
`T_POISON` is the word to say, **"there is an error!"**.

so lexer.lex() is technically the main function to call.
And it will either return a `list[Token]` or `str`.
If it returned an `str` it must be `T_POISON` from utils.py


## Parser overview
The parser is one of the main parts of this compiler. It iterates a list of tokens
and builds a tree from it. It will be the most simplest tree ever.
the tree represents what operation should go firth and which operation
is followed by which.

the parser init is like `Parser(tokens, diagctx)`
here:
- tokens are the list of `Token` outputed by the lexer
- diagctx is an instance of DiagContext of diagnostics.py

After initialization, you have to call `parser.parse()` to get the list of trees.
parser.parse returns `list[Node]` or `list[str]` if there is an error.
if it returns *list[str]* the  it must be `[T_POISON,...]` and that means it has errors.
it can also directly return T_POISON means the file is empty.
