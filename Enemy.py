# Generic Dungeon Game - Enemy Class
# Created - 03/12/2026
# Owner - Xia34_
# Last updated - 18/12/2026

# Imports
import pyxel as px
from sharedFunctions import length

class Enemy:
  def __init__(self, startLoc, endLoc, heat):
    self.loc = startLoc
    self.velocity = [0.0, 0.0]
    self.startLoc = startLoc
    self.endLoc = endLoc
    self.heat = heat
    self.face = 'South'

    self.health = 3
    self.damageCooldown = 0
    self.radius = 0.5
    self.friction = [0.01, 0.05]

    self.state = 'Passive' # Passive, Alert, Spotted
    self.playerLoc = [-1, -1] # Last seen player location
    self.path = [] # Path to player

  #Inputs and debug stuff
  def takeDamage(self, damage=1, direction=[0, 0], ignoreCooldown=False) -> None: #For taking damage
    if ignoreCooldown or not self.damageCooldown:
      self.health = max(0, self.health - damage)
      self.damageCooldown = 64
    for i in range(2):
      self.velocity[i] += direction[i]/240

  def endSort(self, lst) -> list[list]: #Sorts the list by the endLoc index
    return sorted(lst, key=lambda x: x[-1], reverse=True)

  def aStarVisualise(self, HEIGHT, layer, shift) -> None: #Draws the A* stuff
    if layer != 1:
      return

    try:
      scale = HEIGHT/9/16 #Width of a pixel
      for i in range(len(self.path) - 1):
        locX1 = HEIGHT*7/9 + self.path[i][0]*HEIGHT/9 - shift[0] + scale*8
        locY1 = HEIGHT     - self.path[i][1]*HEIGHT/9 + shift[1] + scale*8 - HEIGHT/9
        locX2 = HEIGHT*7/9 + self.path[i + 1][0]*HEIGHT/9 - shift[0] + scale*8
        locY2 = HEIGHT     - self.path[i + 1][1]*HEIGHT/9 + shift[1] + scale*8 - HEIGHT/9
        px.line(locX1, locY1, locX2, locY2, px.COLOR_WHITE)
    except:
      pass

  def aStarNumerical(self, HEIGHT=144, layer=1, shift=[0, 0]) -> None:
    if layer != 1:
      return

    try:
      scale = HEIGHT/9/16 #Width of a pixel
      for tile in self.added:
        locX = HEIGHT*7/9 + tile[0]*HEIGHT/9 - shift[0] + (scale/2 - 0.5)*16
        locY = HEIGHT     - tile[1]*HEIGHT/9 + shift[1] + (scale/2 - 0.5)*16 - HEIGHT/9
        # px.rect(locX, locY, 16, 16, px.COLOR_WHITE)
        px.text(locX, locY, '\n'.join([str(tile[4])[:3], str(tile[6])[:3]]), px.COLOR_BLACK)

      # for tile in self.toAdd:
      #   locX = HEIGHT*7/9 + tile[0]*HEIGHT/9 - shift[0] + (scale/2 - 0.5)*16
      #   locY = HEIGHT     - tile[1]*HEIGHT/9 + shift[1] + (scale/2 - 0.5)*16 - HEIGHT/9
      #   # px.rect(locX, locY, 16, 16, px.COLOR_WHITE)
      #   px.text(locX, locY, '\n'.join([str(tile[4])[:3], str(tile[6])[:3]]), px.COLOR_RED)
    except:
      pass

  #Actions/decisions
  def nearestTiles(self, pos) -> list[list[int]]: #Finds the nearest tiles
    tile = [int(pos[0]), int(pos[1])]

    return [
      [tile[0] + 1, tile[1] + 1],
      [tile[0] + 1, tile[1] - 1],
      [tile[0] + 1, tile[1]],
      [tile[0] - 1, tile[1] + 1],
      [tile[0] - 1, tile[1] - 1],
      [tile[0] - 1, tile[1]],
      [tile[0], tile[1] + 1],
      [tile[0], tile[1] - 1],
      tile
    ]

  def tileOn(self, tiles, tileVars=None) -> list[str]: #Checks what tile type the player is on.
    try:
      loc = [int(self.loc[0]), int(self.loc[1])]
      if tileVars != None:
        return [tiles[loc[0]][loc[1]], tileVars[loc[0]][loc[1]]]
      return [tiles[loc[0]][loc[1]], 'Warm']
    except:
      return ['Tile', 'Warm']

  def doCollision(self, tiles) -> None: #Moves player to avoid sitting inside
    solidTiles = [
      'Wall Top', 'Wall Bottom', 'Wall Left', 'Wall Right', 'Corner Inner', 'Corner Outer',
      'Pillar', 'Boss Door', 'Self Locking Door', 'Arch'
      ]
    pos = [self.loc[0], self.loc[1]]

    nearest = self.nearestTiles(pos)

    for tile in nearest:
      if tile[0] in range(9) and tile[1] in range(9):
        if tiles[tile[0]][tile[1]] in solidTiles: #Start box collision here
          tile = [tile[i] + 0.5 for i in range(2)]

          for axis in range(2):
            axis2 = 0 if axis else 1
              
            if tile[axis] - 0.5 < pos[axis] < tile[axis] + 0.5:
              if tile[axis2] < pos[axis2] < tile[axis2] + self.radius + 0.5:
                pos[axis2] = tile[axis2] + self.radius + 0.5
                self.velocity[axis2] = 0
              elif tile[axis2] - 0.5 - self.radius < pos[axis2] < tile[axis2]:
                pos[axis2] = tile[axis2] - self.radius - 0.5
                self.velocity[axis2] = 0

          #If in range, move player by unit vector * (player rad - |vector|) according to pseudocode
          corners = [
            [tile[0] + 0.5, tile[1] + 0.5],
            [tile[0] + 0.5, tile[1] - 0.5],
            [tile[0] - 0.5, tile[1] + 0.5],
            [tile[0] - 0.5, tile[1] - 0.5]
          ]
          for corner in corners:
            if length(pos, corner) < self.radius:
              vector = [corner[i] - pos[i] for i in range(2)]
              vector = [vector[i]/length(vector) for i in range(2)]
              magnitude = self.radius - length(pos, corner)

              pos = [pos[i] - vector[i]*magnitude for i in range(2)]

    self.loc = [pos[0], pos[1]]

    if self.tileOn(tiles)[0] == 'Hole':
      self.takeDamage(8, ignoreCooldown=True)


  def aStar(self, room) -> list[list[int]]: #Finds a route between the enemy and the player
    solidTiles = [
      'Wall Top', 'Wall Bottom', 'Wall Left', 'Wall Right', 'Corner Inner', 'Corner Outer',
      'Pillar', 'Boss Door', 'Self Locking Door', 'Hole', 'Arch'
      ]
    directions = [[0, 1], [0, -1], [1, 0], [-1, 0], [1, 1], [-1, -1], [1, -1], [-1, 1]]

    if self.playerLoc == [-1, -1]:
      return []
    if room[self.playerLoc[0]][self.playerLoc[1]] in solidTiles:
      return self.path
    
    tile = [int(self.loc[i]) for i in range(2)] # Current tile
    target = self.playerLoc # Last known player location
    #         locX     locY,    prevX, prevY distTo, heuristic,      total
    added = [[tile[0], tile[1], None, None, 0, length(tile, target)*0.99, length(tile, target)*0.99]]
    toAdd = []


    #Initial tiles
    for d in directions:
      nLoc = [tile[0] + d[0], tile[1] + d[1]] # New location
      if nLoc[0] in range(9) and nLoc[1] in range(9) and not room[nLoc[0]][nLoc[1]] in solidTiles: # Checks the tile
        if length(d) == 1 or not (room[nLoc[0]][tile[1]] in solidTiles or room[tile[0]][nLoc[1]] in solidTiles): # Checks the other two tiles
          new = [nLoc[0], nLoc[1], tile[0], tile[1], length(d), length(nLoc, target)*0.99, length(nLoc, target)*0.99 + length(d)]
          toAdd.append(new)

    #Path to the target
    found = False

    if added[-1][0:2] == target:
      found = True

    while not found:
      toAdd = self.endSort(toAdd)
      added.append(toAdd.pop())
      for add in toAdd:
        if add[:2] == added[-1][:2]:
          toAdd.remove(add)

      if added[-1][0:2] == target:
        found = True

      # Check an individual tile surroundings
      for d in directions:
        
        # Check if the tile should be added/how to add the tile
        nLoc = [added[-1][0] + d[0], added[-1][1] + d[1]] # New location
        inAdded = False
        for loc in added:
          if nLoc == loc[:2]:
            inAdded = True
          
        if not inAdded: # Checks if the tile has been added already
          if nLoc[0] in range(9) and nLoc[1] in range(9) and not room[nLoc[0]][nLoc[1]] in solidTiles: # Checks the tile
            if length(d) == 1 or not (room[nLoc[0]][added[-1][1]] in solidTiles or room[added[-1][0]][nLoc[1]] in solidTiles): # Checks the other two tiles
              toAdd.append([nLoc[0], nLoc[1], added[-1][0], added[-1][1], added[-1][4] + length(d), length(nLoc, target)*0.99, added[-1][4] + length(d) + length(nLoc, target)*0.99])

        # Adds a break
        if added[-1][0:2] == target:
          found = True
        if toAdd == []:
          break

      if toAdd == []:
        break

    #Work backwards
    if found:
      path = []
      currTile = added[-1][:2] # Just the location of the next tile
      while currTile != [None, None]:
        for tile in added:
          if tile[:2] == currTile:
            path.append(currTile[:2])
            currTile = tile[2:4]
            break
      path.append(added[0][:2])
      
      self.added = added
      # self.toAdd = toAdd #Only needed if displaying extra A* information
      return path[::-1]

    return self.path

  def lineOfSight(self, player, room) -> bool: #Checks if the enemy has line of sight with the player
    # Vector stuff
    rayVector = [player.loc[i]/16 - (self.loc[i]) for i in range(2)] #Total vector that needs to be covered
    vLength = length(rayVector)
    if vLength == 0:
      return True
    rayV = [rayVector[i]/vLength/5 for i in range(2)] #Vector to increment by
    ray = rayV #Vector that is changed

    solidTiles = [
      'Wall Top', 'Wall Bottom', 'Wall Left', 'Wall Right', 'Corner Inner', 'Corner Outer',
      'Pillar', 'Boss Door', 'Self Locking Door'
      ]

    while length(ray) < length(rayVector):
      pos = [int((self.loc[i] + ray[i])) for i in range(2)]
      if room[pos[0]][pos[1]] in solidTiles:
        return False
      ray = [ray[i] + rayV[i] for i in range(2)]

    return True

  def doFriction(self, tiles, tileVars) -> None: #Handles friction
    if self.tileOn(tiles)[0] == 'Hole':
      return
    
    match self.tileOn(tiles, tileVars)[1]:
      case 'Cold':
        friction = self.friction[0]
      case _:
        friction = self.friction[1]
    for axis in range(2):
      self.velocity[axis] -= friction*self.velocity[axis]

  def walkTo(self, loc, tiles, tileVars) -> None: #Walks to a location
    if length(self.loc, loc) == 0:
      return
    leng = length([loc[i] + 0.5 for i in range(2)], self.loc)
    
    match self.tileOn(tiles, tileVars)[1]:
      case 'Cold':
        friction = self.friction[0]
      case _:
        friction = self.friction[1]
    
    if leng:
      for i in range(2):
        self.velocity[i] += (loc[i] - self.loc[i] + 0.5)/leng*friction*0.0125

  def nextLoc(self) -> list[int]: #Finds the next location to go to in the path
    #Find the current location in the path
    loc = [int(self.loc[i]) for i in range(2)]
    pos = 0
    for i in range(len(self.path)):
      if loc == self.path[i]:
        pos = i

    if self.path == []: #Fixes the code when no path
      return self.loc


    #Find next location (Iterate in a straight line)
    if pos >= len(self.path) - 1:
      return self.path[pos]
    direction = [self.path[pos + 1][i] - self.path[pos][i] for i in range(2)]
    endPos = pos
    for i in range(pos, len(self.path) - 1):
      if [self.path[i + 1][axis] - self.path[i][axis] for axis in range(2)] != direction:
        break
      else:
        endPos = i + 1

    
    return self.path[endPos]

  def walk(self, tiles, tileVars) -> None: #Chooses how to walk
    self.walkTo(self.nextLoc(), tiles, tileVars)

  def enter(self) -> None: #Changes how the Enemy acts when the player enters the room
    self.state = 'Passive'
    self.playerLoc = [-1, -1]
    self.loc = self.startLoc
    self.health = 3

  #Reactionary
  def checkTraps(self, traps) -> None: #Checks the traps to do damage to the player
    for trap in traps:
      if length([trap.loc[i] + 0.5 for i in range(2)], [self.loc[i]/16 for i in range(2)]) < self.radius*1.5:
        if trap.currDirection != [0, 0]:
          self.takeDamage(1, trap.currDirection)


  def update(self, player, tiles, tileVars, traps) -> None:
    if self.lineOfSight(player, tiles):
      self.playerLoc = [int(player.loc[i]/16) for i in range(2)]
      self.state = 'Alert'
    else:
      if self.state == 'Alert':
        self.state = 'Active'

    self.doCollision(tiles)

    self.path = self.aStar(tiles)

    self.walk(tiles, tileVars)

    self.checkTraps(traps)

    for axis in range(2):
      self.loc[axis] += self.velocity[axis]
    self.doFriction(tiles, tileVars)

  def draw(self, HEIGHT, layer, shift) -> None:
    # self.aStarVisualise(HEIGHT, layer, shift)
    # self.aStarNumerical(HEIGHT, layer, shift)

    if layer != 2:
      return

    scale = HEIGHT/9/16 #Width of a pixel
    #      Initial shift|Location shift|Shift for room slide|Shift to fix pos
    locX = HEIGHT*7/9 + self.loc[0]*HEIGHT/9 - shift[0] + (scale/2 - 0.5)*16 - HEIGHT/18
    locY = HEIGHT     - self.loc[1]*HEIGHT/9 + shift[1] + (scale/2 - 0.5)*16 - HEIGHT/18
    match self.heat:
      case 'Cold':
        img = 0
      case 'Hot':
        img = 2
      case _:
        img = 1
    w = 16
    h = 16
    
    match self.face:
      case 'North':
        px.blt(locX, locY, img, 32, 96, w, h, px.COLOR_PURPLE, scale=scale) #Player sprite
      case 'South':
        px.blt(locX, locY, img, 16, 96, w, h, px.COLOR_PURPLE, scale=scale)
      case 'East':
        px.blt(locX, locY, img, 48, 96, -w, h, px.COLOR_PURPLE, scale=scale)
      case _: #West
        px.blt(locX, locY, img, 48, 96, w, h, px.COLOR_PURPLE, scale=scale)
