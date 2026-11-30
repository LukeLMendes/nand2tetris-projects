import re

keywords = {"class", "constructor", "function", "method", "field", "static", "var", "int", "char", "boolean",
           "void", "true", "false", "null", "this", "let", "do", "if", "else", "while", "return" }
symbols = {"{", "}", "(", ")", "[", "]", ".", ",", ";", "+", "-", "*", "/", "&", "|", "<", ">" "=", "~"}

class JackTockenizer:
  def __init__(self, path):
    with open(path, "r") as file:
      code = [
        line for line in file
        if line.strip() and not(line.strip().startswith("//")) ## no white spaces or line comments
      ]
    index = 0;
    for i in range (code.__len__()):
      code[i] = code[i].strip() #deletes whites spaces from the edges of the line

      ## deletes blocks of comments
      if code[i] == "/*" or code[i] == "/**":
        index = i

      if code[i] == "*/":
        del self.code[index:i+1]
      ##

    # divide the code into tokens
    self.tokens = [t for line in code for t in re.findall(r"[^\s\{\}\(\)\[\]\.\,\;\+\-\*\/\&\|\<\>\=\~]+|[\{\}\(\)\[\]\.\,\;\+\-\*\/\&\|\<\>\=\~]", line)]

    self.indice = -1

  def hasMoreTokens(self):
    if self.indice < len(self.tokens)-1:
      return True
    else:
      return False

  def advance(self):
    self.indice += 1


  def isIdentifier(string):
    return re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", string) is not None


  def tokenType(self):
    currentToken = self.token[self.indice]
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
      if '"' not in currentToken and "\n" not in currentToken:
        return "STRING_CONST"

  def keyword(self):
    return self.token[self.indice].upper()

  def symbol(self):
    return self.token[self.indice]

  def identifier(self):
    return self.token[self.indice]

  def intVal(self):
    return self.token[self.indice]

  def stringVal(self):
    return self.token[self.indice]






