from utils import (
    T_ADD,
    T_SUB,
    T_MUL,
    T_DIV,
    T_MOD,
    T_QUS,
    T_IDEN,
    T_LPAN1,
    T_LPAN2,
    T_LPAN3,
    T_RPAN1,
    T_RPAN2,
    T_RPAN3,
    T_KEY,
    T_NEQ,
    T_ARROW,
    T_COLON,
    T_COMMA,
    T_EOS,
    T_EQ,
    T_EQS,
    T_GT,
    T_LT,
    T_LITERAL,
    T_SQUTE,
    T_POISON,
    NUMBERS,
    ALPHABETS,
    keywords,
)

from diagnostical import Span, Diagnostics


class Token:
    def __init__(self, ty, pos: Span, val=0, typ=0):
        self.type = ty
        self.value = val
        self.typer = typ
        self.pos = pos

    def __repr__(self):
        if self.type == T_LITERAL:
            return f"{self.value}:{self.typer}=>{self.type}"

        if self.value:
            return f"{self.value}=>{self.type}"

        return f"{self.type}"

    def __eq__(self, other):
        return self.type == other

    def __ne__(self, other):
        return self.type != other


class Lexer:

    def __init__(self, text, diagctx):
        self.pos = -1
        self.text = text
        self.cur = None
        self.span_cur = -1
        self.ln = 0
        self.diagctx = diagctx
        self.next_chr()

    def next_chr(self):
        self.pos += 1
        self.span_cur += 1

        if len(self.text) > self.pos:
            self.cur = self.text[self.pos]
        else:
            self.cur = None

    def lex(self) -> list[Token] | str:

        tokens: list[Token] = []

        while self.cur is not None:

            if self.cur in ALPHABETS+'_':
                tokens.append(self.makeIdentifier())

            elif self.cur in NUMBERS:
                tokens.append(self.makeNumber())

            elif self.cur == ' ':  # space char
                self.next_chr()

            elif self.cur == '\n':  # new line
                self.ln += 1
                self.span_cur = -1
                self.next_chr()

            elif self.cur == '\t':  # tab char
                self.next_chr()
                self.span_cur += 3

            elif self.cur == '+':
                tokens.append(self.single(T_ADD))

            elif self.cur == '-':
                tokens.append(self.single(T_SUB))

            elif self.cur == '*':
                tokens.append(self.single(T_MUL))

            elif self.cur == '/':
                tokens.append(self.single(T_DIV))

            elif self.cur == '%':
                tokens.append(self.single(T_MOD))

            elif self.cur == '?':
                tokens.append(self.single(T_QUS))

            elif self.cur == ':':
                tokens.append(self.single(T_COLON))

            elif self.cur == ',':
                tokens.append(self.single(T_COMMA))

            elif self.cur in ('=', '!'):
                tokens.append(self.makeEqs())

            elif self.cur == '<':
                tokens.append(self.makeLTorGT(T_LT))

            elif self.cur == '>':
                tokens.append(self.makeLTorGT(T_GT))

            elif self.cur == '(':
                tokens.append(self.single(T_LPAN1))

            elif self.cur == ')':
                tokens.append(self.single(T_RPAN1))

            elif self.cur == '{':
                tokens.append(self.single(T_LPAN2))

            elif self.cur == '}':
                tokens.append(self.single(T_RPAN2))

            elif self.cur == '[':
                tokens.append(self.single(T_LPAN3))

            elif self.cur == ']':
                tokens.append(self.single(T_RPAN3))

            elif self.cur == '"':
                tokens.append(self.makeString())

            elif self.cur == '\'':
                tokens.append(self.makeChar())

            elif self.cur == ";":
                tokens.append(self.single(T_EOS))

            # comment remover
            elif self.cur == "#":
                while self.cur not in ('\n', '', None):
                    self.next_chr()

                self.next_chr()  # to escape the \n or eof
                self.ln += 1
                self.span_cur = 0
            else:
                self.diagctx.emit(Diagnostics(
                    f"unknown symbol '{self.cur}' is used",
                    "L0638",
                    Span(
                        (self.ln, self.span_cur),
                        (self.ln, self.span_cur+1)
                    ),
                    smsg="remove this"
                ))

                self.next_chr()

        return tokens if T_POISON not in tokens else T_POISON

    def single(self, symbol):
        self.next_chr()
        return Token(
            symbol,
            Span(
                (self.ln, self.span_cur),
                (self.ln, self.span_cur+1)
            )
        )

    def makeLTorGT(self, toktype):
        start_pos = (self.ln, self.span_cur)
        self.next_chr()

        if self.cur == '=':
            self.next_chr()
            pos = Span(start_pos, (self.ln, self.span_cur+1))
            return Token(toktype+"E", pos)

        pos = Span(start_pos, (self.ln, self.span_cur+1))
        return Token(toktype, pos)

    def makeEqs(self):
        eqs = ''
        start_pos = (self.ln, self.span_cur)

        while (self.cur is not None and self.cur in ('=', '>', '!')):
            eqs += self.cur
            self.next_chr()

        pos = Span(start_pos, (self.ln, self.span_cur))

        if eqs == '=':
            return Token(T_EQ, pos)

        if eqs == '==':
            return Token(T_EQS, pos)

        if eqs == '!=':
            return Token(T_NEQ, pos)

        if eqs == '=>':
            return Token(T_ARROW, pos)

        self.diagctx.emit(Diagnostics(
            f"unknown symbol '{eqs}' is used",
            "L0647",
            pos,
            smsg="currect this"
        ))
        return T_POISON

    def makeNumber(self):
        num_str = ''
        dots = 0
        have_error = False
        start_pos = (self.ln, self.span_cur)

        while (self.cur is not None and self.cur in NUMBERS+'.'):

            if self.cur == '.':
                dots += 1
            if dots > 1:
                have_error = True

            num_str += self.cur
            self.next_chr()

        pos = Span(start_pos, (self.ln, self.span_cur+1))

        if have_error:
            self.diagctx.emit(Diagnostics(
                f"invalid number {num_str} with many dots",
                "L0650",
                pos,
                smsg="remove the extra dots"
            ))
            return T_POISON

        if dots == 1:
            return Token(T_LITERAL, pos, float(num_str), "float")

        return Token(T_LITERAL, pos, int(num_str), "int")

    def makeString(self):
        start_pos = (self.ln, self.span_cur)
        self.next_chr()
        string = ''

        while self.cur not in (None, '"'):

            if self.cur == '\n':
                self.ln += 1
                self.span_cur = -1
                string += '\n'
                self.next_chr()
                continue

            if self.cur == '\t':
                string += '\t'
                self.next_chr()
                self.span_cur += 3
                continue

            res = self.makeEscapeSequence()
            if res is None:
                string += self.cur
                self.next_chr()

            elif res != "error":
                string += res
                self.next_chr()


        if self.cur is None:
            self.diagctx.emit(Diagnostics(
                "we do not like to end a string without a pairing \"",
                "L0487",
                Span(start_pos, (self.ln, self.span_cur+1))
            ))
            return T_POISON

        self.next_chr()  # consume the "

        pos = Span(start_pos, (self.ln, self.span_cur+1))

        return Token(T_LITERAL, pos, str(string), "string")

    def makeChar(self):

        start_pos = (self.ln, self.span_cur)

        self.next_chr()  # consume the '

        if self.cur == "\'":
            self.next_chr()
            return Token(
                T_SQUTE,
                Span(start_pos, (self.ln, self.span_cur+1)),
                '',
                'char'
            )

        res = self.makeEscapeSequence()

        if res is None:
            res = self.cur
            self.next_chr()

        # we are passing error because makeEscapeSequence will take care of it

        # else we have the escape and we don't have to advance

        if self.cur != "\'":
            self.diagctx.emit(Diagnostics(
                "we expected a single quite to end this character",
                "L0304",
                Span(start_pos, (self.ln, self.span_cur)),
                _help="place an \' after a valid character"
            ))
            return T_POISON

        self.next_chr()

        if res != "error":
            return Token(
                T_SQUTE,
                Span(start_pos, (self.ln, self.span_cur)),
                res,
                "char"
            )
        else:
            return T_POISON

    def makeEscapeSequence(self) -> str | None:

        start_pos = (self.ln, self.span_cur)
        result = None

        if self.cur == '\\':
            self.next_chr()

            if self.cur == 'n':
                result = '\n'

            elif self.cur == 't':
                result = '\t'

            elif self.cur == '"':
                result = '\"'

            elif self.cur == "'":
                result = '\''

            elif self.cur == '\\':
                result = '\\'

            else:
                self.diagctx.emit(Diagnostics(
                    f"invalid escape sequence '\\{self.cur}' is used",
                    "L0663",
                    Span(start_pos, (self.ln, self.span_cur+1)),
                    smsg="remove this"
                ))
                result = "error"

            # clearing the escape
            self.next_chr()

        return result

    def makeIdentifier(self):
        iden = ''

        start_pos = (self.ln, self.span_cur)

        while (self.cur is not None and self.cur in ALPHABETS+'_'+NUMBERS):
            iden += self.cur

            self.next_chr()

        pos = Span(start_pos, (self.ln, self.span_cur+1))

        if iden in keywords:
            return Token(T_KEY, pos, str(iden))

        if iden in ("true", "false"):
            return Token(
                T_LITERAL,
                pos,
                iden == "true",
                "bool"
            )

        return Token(T_IDEN, pos, str(iden))
