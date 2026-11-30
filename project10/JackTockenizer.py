import re

keywords = {"class", "constructor", "function", "method", "field", "static", "var", "int", "char", "boolean",
           "void", "true", "false", "null", "this", "let", "do", "if", "else", "while", "return" }
symbols = {"{", "}", "(", ")", "[", "]", ".", ",", ";", "+", "-", "*", "/", "&", "|", "<", ">", "=", "~"}

class JackTockenizer:
  def __init__(self, path):
    with open(path, "r") as file:
      code = file.read()

    # divide the code into tokens
    tokens = re.findall(r'"[^"\n]*"|//[^\n]*|/\*[\s\S]*?\*/|[^\s\{\}\(\)\[\]\.\,\;\+\-\*\/\&\|\<\>\=\~\"]+|[\{\}\(\)\[\]\.\,\;\+\-\*\/\&\|\<\>\=\~]', code)

    ## deletes line comments and blocks of comments
    self.tokens = [t for t in tokens if not(t.startswith("//")) and not(t.startswith("/*"))]
    ##

    self.indice = -1

  def hasMoreTokens(self):
    if self.indice < len(self.tokens)-1:
      return True
    else:
      return False

  def advance(self):
    self.indice += 1


  def isIdentifier(self, string):
    return re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", string) is not None


  def tokenType(self):
    currentToken = self.tokens[self.indice]
    if currentToken in keywords:
      return "KEYWORD"
    elif currentToken in symbols:
      return "SYMBOL"
    elif currentToken.isdecimal():
      number = int(currentToken)
      if number >= 0 and number <= 32767:
        return "INT_CONST"
      else:
        print("number out of bounds.")
    elif self.isIdentifier(currentToken):
      return "IDENTIFIER"
    else:
      if re.fullmatch(r'"[^"\n]*"', currentToken): # string constants dont contain double quotes or newlines in 'em
        return "STRING_CONST"

  def keyword(self):
    return self.tokens[self.indice].upper()

  def symbol(self):
    return self.tokens[self.indice]

  def identifier(self):
    return self.tokens[self.indice]

  def intVal(self):
    return int(self.tokens[self.indice])

  def stringVal(self):
    return self.tokens[self.indice][1:-1] # without the double quotes
