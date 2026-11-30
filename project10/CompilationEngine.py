ops ={"+", "-", "*", "/", "&", "|", "<", ">", "="}
unaryOps = {"-", "~"}
keywordConstants = {"true", "false", "null", "this"}
statementKeywords = {"let", "if", "while", "do", "return"}
tokenTags = {"KEYWORD": "keyword", "SYMBOL": "symbol", "IDENTIFIER": "identifier",
             "INT_CONST": "integerConstant", "STRING_CONST": "stringConstant"}

class CompilationEngine:
  def __init__(self, tokenizer, file):
    self.tokenizer = tokenizer # input: the tokenizer of the .jack file
    self.file = file # output: the .xml file, already open for writing
    self.indentation = 0
    self.tokenizer.advance() # makes the first token the current token


  ## auxiliary methods

  def currentToken(self):
    tokenType = self.tokenizer.tokenType()
    if tokenType == "KEYWORD":
      return self.tokenizer.keyword().lower()
    elif tokenType == "SYMBOL":
      return self.tokenizer.symbol()
    elif tokenType == "IDENTIFIER":
      return self.tokenizer.identifier()
    elif tokenType == "INT_CONST":
      return str(self.tokenizer.intVal())
    else:
      return self.tokenizer.stringVal()

  def isToken(self, *values): # checks if the current token is one of these keywords or symbols
    if self.tokenizer.tokenType() == "KEYWORD" or self.tokenizer.tokenType() == "SYMBOL":
      return self.currentToken() in values
    else:
      return False

  def writeLine(self, text):
    self.file.write("  " * self.indentation + text + "\n")

  def openTag(self, tag):
    self.writeLine("<" + tag + ">")
    self.indentation += 1

  def closeTag(self, tag):
    self.indentation -= 1
    self.writeLine("</" + tag + ">")

  def process(self): # writes the current token in the xml and advances to the next one
    tag = tokenTags[self.tokenizer.tokenType()]

    ## <, >, " and & are used by the xml, so they are written as &lt; &gt; &quot; &amp;
    token = self.currentToken().replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    ##

    self.writeLine("<" + tag + "> " + token + " </" + tag + ">")
    if self.tokenizer.hasMoreTokens():
      self.tokenizer.advance()

  def compileSubroutineCall(self): # the current token is the one after the first identifier: ( or .
    if self.isToken("."):
      self.process() # .
      self.process() # subroutineName
    self.process() # (
    self.compileExpressionList()
    self.process() # )

  ##


  ## program structure

  # 'class' className '{' classVarDec* subroutineDec* '}'
  def compileClass(self):
    self.openTag("class")
    self.process() # class
    self.process() # className
    self.process() # {
    while self.isToken("static", "field"):
      self.compileClassVarDec()
    while self.isToken("constructor", "function", "method"):
      self.compileSubroutine()
    self.process() # }
    self.closeTag("class")

  # ('static' | 'field') type varName (',' varName)* ';'
  def compileClassVarDec(self):
    self.openTag("classVarDec")
    self.process() # static or field
    self.process() # type
    self.process() # varName
    while self.isToken(","):
      self.process() # ,
      self.process() # varName
    self.process() # ;
    self.closeTag("classVarDec")

  # ('constructor' | 'function' | 'method') ('void' | type) subroutineName '(' parameterList ')' subroutineBody
  def compileSubroutine(self):
    self.openTag("subroutineDec")
    self.process() # constructor, function or method
    self.process() # void or type
    self.process() # subroutineName
    self.process() # (
    self.compileParameterList()
    self.process() # )
    self.compileSubroutineBody()
    self.closeTag("subroutineDec")

  # ((type varName) (',' type varName)*)?
  def compileParameterList(self):
    self.openTag("parameterList")
    if not(self.isToken(")")): # the list can be empty
      self.process() # type
      self.process() # varName
      while self.isToken(","):
        self.process() # ,
        self.process() # type
        self.process() # varName
    self.closeTag("parameterList")

  # '{' varDec* statements '}'
  def compileSubroutineBody(self):
    self.openTag("subroutineBody")
    self.process() # {
    while self.isToken("var"):
      self.compileVarDec()
    self.compileStatements()
    self.process() # }
    self.closeTag("subroutineBody")

  # 'var' type varName (',' varName)* ';'
  def compileVarDec(self):
    self.openTag("varDec")
    self.process() # var
    self.process() # type
    self.process() # varName
    while self.isToken(","):
      self.process() # ,
      self.process() # varName
    self.process() # ;
    self.closeTag("varDec")

  ##


  ## statements

  # statement*
  def compileStatements(self):
    self.openTag("statements")
    while self.isToken(*statementKeywords):
      if self.isToken("let"):
        self.compileLet()
      elif self.isToken("if"):
        self.compileIf()
      elif self.isToken("while"):
        self.compileWhile()
      elif self.isToken("do"):
        self.compileDo()
      else:
        self.compileReturn()
    self.closeTag("statements")

  # 'let' varName ('[' expression ']')? '=' expression ';'
  def compileLet(self):
    self.openTag("letStatement")
    self.process() # let
    self.process() # varName
    if self.isToken("["): # array element
      self.process() # [
      self.compileExpression()
      self.process() # ]
    self.process() # =
    self.compileExpression()
    self.process() # ;
    self.closeTag("letStatement")

  # 'if' '(' expression ')' '{' statements '}' ('else' '{' statements '}')?
  def compileIf(self):
    self.openTag("ifStatement")
    self.process() # if
    self.process() # (
    self.compileExpression()
    self.process() # )
    self.process() # {
    self.compileStatements()
    self.process() # }
    if self.isToken("else"):
      self.process() # else
      self.process() # {
      self.compileStatements()
      self.process() # }
    self.closeTag("ifStatement")

  # 'while' '(' expression ')' '{' statements '}'
  def compileWhile(self):
    self.openTag("whileStatement")
    self.process() # while
    self.process() # (
    self.compileExpression()
    self.process() # )
    self.process() # {
    self.compileStatements()
    self.process() # }
    self.closeTag("whileStatement")

  # 'do' subroutineCall ';'
  def compileDo(self):
    self.openTag("doStatement")
    self.process() # do
    self.process() # subroutineName, className or varName
    self.compileSubroutineCall()
    self.process() # ;
    self.closeTag("doStatement")

  # 'return' expression? ';'
  def compileReturn(self):
    self.openTag("returnStatement")
    self.process() # return
    if not(self.isToken(";")): # the expression is optional
      self.compileExpression()
    self.process() # ;
    self.closeTag("returnStatement")

  ##


  ## expressions

  # term (op term)*
  def compileExpression(self):
    self.openTag("expression")
    self.compileTerm()
    while self.isToken(*ops):
      self.process() # op
      self.compileTerm()
    self.closeTag("expression")

  # integerConstant | stringConstant | keywordConstant | varName | varName '[' expression ']' |
  # '(' expression ')' | (unaryOp term) | subroutineCall
  def compileTerm(self):
    self.openTag("term")
    tokenType = self.tokenizer.tokenType()
    if tokenType == "INT_CONST" or tokenType == "STRING_CONST":
      self.process() # integerConstant or stringConstant
    elif self.isToken(*keywordConstants):
      self.process() # true, false, null or this
    elif self.isToken("("):
      self.process() # (
      self.compileExpression()
      self.process() # )
    elif self.isToken(*unaryOps):
      self.process() # - or ~
      self.compileTerm()
    else:
      ## identifier: the next token tells if it is a variable, an array element or a subroutine call
      self.process() # varName, subroutineName or className
      if self.isToken("["): # array element
        self.process() # [
        self.compileExpression()
        self.process() # ]
      elif self.isToken("(", "."): # subroutine call
        self.compileSubroutineCall()
      ## any other token is not part of this term
    self.closeTag("term")

  # (expression (',' expression)*)?
  def compileExpressionList(self):
    self.openTag("expressionList")
    count = 0
    if not(self.isToken(")")): # the list can be empty
      self.compileExpression()
      count += 1
      while self.isToken(","):
        self.process() # ,
        self.compileExpression()
        count += 1
    self.closeTag("expressionList")
    return count

  ##
