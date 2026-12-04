# Generic Dungeon Game - Enemy Class
# Created - 03/12/2026
# Owner - Xia34_
# Last updated - 03/12/2026

# Imports
import pyxel as px
from sharedFunctions import length

class Enemy:
  def __init__(self, startLoc, room):
    self.loc = startLoc
    self.startLoc = startLoc

    self.state = 'Passive' # Passive, Alert, Spotted
    self.playerLoc = [-1, -1] # Last seen player location
    self.path = [] # Path to player

  def endSort(self, lst) -> list[list]: #Sorts the list by the end index
    return sorted(lst, key=lambda x: x[-1], reverse=True)

  def aStar(self, room) -> list[list[int]]: #Finds a route between the enemy and the player
    solidTiles = [
      'Wall Top', 'Wall Bottom', 'Wall Left', 'Wall Right', 'Corner Inner', 'Corner Outer',
      'Pillar', 'Boss Door', 'Self Locking Door'
      ]

    if self.playerLoc == [-1, -1]:
      return []
    
    tile = [int(self.loc[i]) for i in range(2)] #Current tile
    target = [int(self.playerLoc[0]/16) for i in range(2)]
    #         locX     locY,    prevX, prevY distTo, heuristic,      total
    added = [[tile[0], tile[1], None, None, 0, length(tile, target), length(tile, target)]]
    toAdd = []


    #Initial tiles
    for d in [[0, 1], [0, -1], [1, 0], [1, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]]:
      nLoc = [tile[0] + d[0], tile[1] + d[1]] # New location
      if not room.tiles[nLoc[0]][nLoc[1]] in solidTiles: # Checks the tile
        if length(d) == 1 or not (room.tiles[nLoc[0]][tile[1]] in solidTiles or room.tiles[tile[0]][nLoc[1]] in solidTiles): # Checks the other two tiles
          toAdd += [nLoc[0], nLoc[1], tile[0], tile[1], length(d), length(nLoc, target), length(nLoc, target) + length(d)]

    #Path to the target
    found = False
    while not found:
      toAdd = self.endSort(toAdd)
      added.append(toAdd.pop())
      for d in [[0, 1], [0, -1], [1, 0], [1, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]]:
        nLoc = [added[-1][0] + d[0], added[-1][1] + d[1]] # New location
        if not room.tiles[nLoc[0]][nLoc[1]] in solidTiles: # Checks the tile
          if length(d) == 1 or not (room.tiles[nLoc[0]][tile[1]] in solidTiles or room.tiles[tile[0]][nLoc[1]] in solidTiles): # Checks the other two tiles
            replace = False
            for i in toAdd:
              if i[0:2] == nLoc:
                i = [nLoc[0], nLoc[1], added[-1][0], added[-1][1], length(d), length(nLoc, target), length(nLoc, target) + length(d)]
                replace = True
            if not replace:
              toAdd += [nLoc[0], nLoc[1], added[-1][0], added[-1][1], length(d), length(nLoc, target), length(nLoc, target) + length(d)]

      if added[-1][0:2] == target:
        found = True

    #Work backwards
    path = []
    currTile = added[-1]
    while currTile[2:4] != [None, None]:
      path.append(currTile[:2])
      currTile = currTile[3:5]
    
    return path[::-1]

  def lineOfSight(self, player, room) -> bool: #Checks if the enemy has line of sight with the player.
    # Vector stuff
    rayVector = [player.location[i]/16 - self.loc[i] for i in range(2)] #Total vector that needs to be covered
    vLength = length(rayVector)
    rayV = [rayVector[i]/vLength/5 for i in range(2)] #Vector to increment by
    ray = rayV #Vector that is changed

    solidTiles = [
      'Wall Top', 'Wall Bottom', 'Wall Left', 'Wall Right', 'Corner Inner', 'Corner Outer',
      'Pillar', 'Boss Door', 'Self Locking Door'
      ]

    while length(ray) < length(rayVector):
      pos = [int((self.loc[i] + ray[i])) for i in range(2)]
      if room.tiles[pos[0]][pos[1]] in solidTiles:
        return False
      ray = [ray[i] + rayV[i] for i in range(2)]
    
    return True


  def update(self, player, room) -> None:
    if self.lineOfSight(player, room):
      self.playerLoc = [player.location[i]/16 for i in range(2)]

  def draw(self, HEIGHT, shift) -> None:
    for tile in self.path:
      px.rect(tile[0]*HEIGHT/9 - shift[0], HEIGHT - tile[1]*HEIGHT/9 + shift[1], 16, 16, px.COLOR_WHITE)
