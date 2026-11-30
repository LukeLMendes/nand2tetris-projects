import os
import sys
from JackTockenizer import JackTockenizer
from CompilationEngine import CompilationEngine

class JackAnalyzer:
  def __init__(self, source):
    ## source can be a Xxx.jack file or a folder with one or more .jack files
    if os.path.isdir(source):
      self.files = [os.path.join(source, name) for name in sorted(os.listdir(source)) if name.endswith(".jack")]
    else:
      self.files = [source]
    ##

  def analyze(self):
    for path in self.files:
      tokenizer = JackTockenizer(path) # creates a tokenizer from the Xxx.jack file
      with open(path[:-len(".jack")] + ".xml", "w") as file: # creates Xxx.xml in the same folder (overwrites it if it exists)
        engine = CompilationEngine(tokenizer, file)
        engine.compileClass() # the first routine called must be compileClass


if __name__ == "__main__":
  if len(sys.argv) != 2:
    print("usage: python JackAnalyzer.py source")
  else:
    analyzer = JackAnalyzer(sys.argv[1])
    analyzer.analyze()
