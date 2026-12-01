# Generic Dungeon Game - Shared Functions
# Created - 31/10/2026
# Owner - Xia34_
# Last updated - 27/11/2026

# Imports
from hashlib import sha3_256

#Functions
def hash(string) -> str: # The inbuilt python hash method is finicky
  return sha3_256(str(string).encode('utf-8')).hexdigest()

def posNeg(num) -> int: #returns if a number is positive or negative
  if not num:
    return 0
  if num > 0:
    return 1
  else:
    return -1

def length(vector1, vector2=None) -> float: #Returns a float length from a vector e.g v -> |v|
  if vector2 != None:
    return ((vector1[0] - vector2[0])**2 + (vector1[1] - vector2[1])**2)**0.5
  return (vector1[0]**2 + vector1[1]**2)**0.5
