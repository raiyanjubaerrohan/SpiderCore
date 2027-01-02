"""parses the tokens"""

from utils import (
    T_EOF,
    T_EOS,
    T_LITERAL,
    T_ADD,
    T_SUB,
    T_MOD,
    T_MUL,
    T_DIV,

    T_LPAN1,
    T_LPAN2,
    T_LPAN3,
    T_RPAN1,
    T_RPAN2,
    T_RPAN3,

    T_POISON,
    Container,
)
from diagnostical import Diagnostic, DiagContext, Span
from nodes import (
    ConstantNode,
    BinOpNode,
)
from lexical import Token


class Parser:
    """this class parses the given tokens and makes a tree from it"""

    def __init__(self, diagctx: DiagContext, tokens: list[Token]):
        self.cur_tok: Token = None
        self.cur_pos: int = -1
        self.tokens: list[Token] = tokens
        self.diagctx = diagctx
        self.eoe = [T_EOS]
        self.start_pos: Span = None

        # we have to advance first
        self.next_tok()

    def next_tok(self) -> bool:
        "advances the token counter and current token"

        self.cur_pos += 1
        if len(self.tokens) > self.cur_pos:
            self.cur_tok = self.tokens[self.cur_pos]
            return False

        self.cur_tok = T_EOF
        return True

    def expr(self, min_bp=0):
        """parses and expression.
        never advances the token ahead from the end(eoe)"""

        left = self.factor()
        if left == T_POISON:
            return T_POISON

        if self.cur_tok == T_EOF:
            self.diagctx.emit(Diagnostic(
                f"expected one of {set(self.eoe)} but got to the end",
                "P0207",
                left.span
            ))
            return T_POISON

        while self.cur_tok not in Container(*self.eoe):
            op = self.cur_tok

            if op == T_RPAN1:
                return left

            lbp, rbp = self.get_infix(op)
            if lbp == rbp:
                self.sync()
                return T_POISON

            if min_bp > lbp:
                break

            if self.next_tok():
                self.diagctx.emit(Diagnostic(
                    "expected an operand on the right",
                    "P0306",
                    left.span + op.span
                ))
                self.sync()
                return T_POISON

            right = self.expr(rbp)

            # now deciding which to move
            if lbp in (5, 7):
                left = BinOpNode(op, left, right, left.span + right.span)

        return left

    def parse_lpan1(self):
        last_pos = self.cur_tok.span
        if self.next_tok():
            self.diagctx.emit(Diagnostic(
                "expected an expression after '(' but got to the end",
                "P0308",
                self.start_pos + last_pos
            ))
            # we don't have to sync
            return T_POISON

        result = self.expr()
        if result == T_POISON:
            return T_POISON

        if err := self.expect(T_RPAN1):
            self.diagctx.emit(err)
            self.sync()
            return T_POISON

        self.next_tok()  # consume ')'
        return result

    def factor(self, min_bp=0):
        "parses a factor. It will always advance on token ahead."

        tok = self.cur_tok

        if tok == T_LPAN1:
            return self.parse_lpan1()

        # the base case
        if tok == T_LITERAL and tok.typer in ("int", "char", "float", "string"):
            const = ConstantNode(tok.value, tok.span, tok.typer)
            self.next_tok()
            return const

        self.diagctx.emit(Diagnostic(
            "invalid prefix or postfix",
            "P0304",
            self.cur_tok.span
        ))
        self.sync()
        return T_POISON

    def get_infix(self, op):
        "returns the binding power of an operator"

        if op.type in (T_ADD, T_SUB):
            return 5, 6

        if op.type in (T_MUL, T_DIV, T_MOD):
            return 7, 8

        self.diagctx.emit(Diagnostic(
            "unknown infix operator",
            "P0302",
            op.span
        ))
        return 0, 0

    def expect(self, *v, isType=True) -> Diagnostic | None:

        if self.cur_tok == T_EOF:
            return Diagnostic(
                f"expected one of this {set(v)} but got at the end",
                "P0278",
                self.start_pos
            )

        if isType:
            if self.cur_tok.type not in v:
                return Diagnostic(
                    "expected the type of it as one of this:"
                    f"{set(v)}, but got {self.cur_tok.type}",
                    "P0207",
                    self.cur_tok.pos,
                    smsg="replace it"
                )
        else:
            if self.cur_tok.value not in v:
                return Diagnostic(
                    f"expected the value of it as one of this:"
                    f"{set(v)}, but got {self.cur_tok.value}",
                    "P0208",
                    self.cur_tok.pos,
                    smsg="replace it"
                )

        return None

    def route(self):
        self.start_pos = self.cur_tok.span
        # choose the routes

        # else just the expression with eos
        result = self.expr()
        if result == T_POISON:
            return T_POISON

        if err := self.expect(T_EOS):
            self.diagctx.emit(err)
            return T_POISON

        # consume the eos
        self.next_tok()

        return result

    def sync(self):
        # we will advance the token up to end or
        # a starting token or an ending token
        while (self.cur_tok not in self.eoe) or (self.cur_tok != T_EOF):
            # we will check the other conditions here
            self.next_tok()

    def parse(self):
        "routes everything to it appropriate function"

        ast = []

        while self.cur_tok != T_EOF:
            result = self.route()
            ast.append(result)

        return ast if ast != [] else T_POISON
