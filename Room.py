# Generic Dungeon Game - Room Class
# Created - 31/10/2026
# Owner - Xia34_
# Last updated - 14/12/2026

# Imports
import random as rng
from math import e
from datetime import datetime
import pyxel as px
from sharedFunctions import *
from Trap import Trap
from Enemy import Enemy

class Room: #Room class
  def __init__(self, location, totalRooms, map, toAdd, roomType='Normal'):
    self.location = location
    self.hash = hash(str(location) + str(datetime.now())[:10])
    
    self.chest = ['None', -1, -1]
    self.makeConnections(location, totalRooms, map, toAdd, roomType)
    self.roomType = roomType
    self.roomFound = False

  def choiceConnection(self, totalRooms, roomsAdded, direction='') -> str: #Chooses what type of connection to put
    rng.seed = hash(self.hash + direction + 'Change')
    if totalRooms > roomsAdded:
      probability = 1-e**((-1)*(totalRooms - roomsAdded)*2/totalRooms)
      if rng.binomialvariate(p=probability):
        if rng.binomialvariate(p=0.8):
          return 'Arch'
        return 'Seamless'
    return 'None'
  
  def makeConnections(self, location, totalRooms, map, toAdd, roomType) -> None: #Chooses what connections the room will have and returns rooms to make
    if roomType == 'Normal':
      self.North = 'None'
      self.South = 'None'
      self.West = 'None'
      self.East = 'None'
      
      #Try adding connections
      try: # Main: North
        self.North = map[str([location[0], location[1] + 1])].South
      except:
        self.North = self.choiceConnection(totalRooms, len(map) + len(toAdd), 'North')

      try: # Main: South
        self.South = map[str([location[0], location[1] - 1])].North
      except:
        self.South = self.choiceConnection(totalRooms, len(map) + len(toAdd), 'South')

      try: # Main: West
        self.West = map[str([location[0] - 1, location[1]])].East
      except:
        self.West = self.choiceConnection(totalRooms, len(map) + len(toAdd), 'West')

      try: # Main: East
        self.East = map[str([location[0] + 1, location[1]])].West
      except:
        self.East = self.choiceConnection(totalRooms, len(map) + len(toAdd), 'East')
      
    
    elif roomType == 'Node':
      self.North = 'Boss Door'

      #50% chance for each of the rooms to have a link
      rng.seed(hash(str(self.hash) + 'South'))
      if rng.binomialvariate(p=0.95):
        self.South = 'Arch'
      else:
        self.South = 'None'
      rng.seed(hash(str(self.hash) + 'West'))
      if rng.binomialvariate(p=0.95):
        self.West = 'Arch'
      else:
        self.West = 'None'
      rng.seed(hash(str(self.hash) + 'East'))
      if rng.binomialvariate(p=0.95):
        self.East = 'Arch'
      else:
        self.East = 'None'
    
    elif roomType == 'Boss':
      self.North = 'None'
      self.South = 'Self Locking Door'
      self.East = 'None'
      self.West = 'None'


  #Building stuff within a room
  def roomSides(self) -> None: #Fixes the sides of the room
    for i in range(1, 8): #Make walls
      self.tiles[0][i] = 'Wall Left'
      self.tiles[8][i] = 'Wall Right'
      self.tiles[i][0] = 'Wall Bottom'
      self.tiles[i][8] = 'Wall Top'
    
    self.tiles[0][0] = 'Corner Inner'
    self.tiles[8][8] = 'Corner Inner'
    self.tiles[0][8] = 'Corner Inner'
    self.tiles[8][0] = 'Corner Inner'

    #Connections
    if self.North == 'Seamless':
      for x in range(1, 8):
        self.tiles[x][8] = 'Tile'
      self.tiles[0][8] = 'Wall Left'
      self.tiles[8][8] = 'Wall Right'
    elif self.North != 'None':
      self.tiles[4][8] = self.North

    if self.South == 'Seamless':
      for x in range(1, 8):
        self.tiles[x][0] = 'Tile'
      self.tiles[0][0] = 'Wall Left'
      self.tiles[8][0] = 'Wall Right'
    elif self.South != 'None':
      self.tiles[4][0] = self.South

    if self.West == 'Seamless':
      for y in range(1, 8):
        self.tiles[0][y] = 'Tile'
      if self.tiles[0][0] == 'Wall Left':
        self.tiles[0][0] = 'Corner Outer'
      else:
          self.tiles[0][0] = 'Wall Bottom'
      if self.tiles[0][8] == 'Wall Left':
        self.tiles[0][8] = 'Corner Outer'
      else:
        self.tiles[0][8] = 'Wall Top'
    elif self.West != 'None':
      self.tiles[0][4] = self.West

    if self.East == 'Seamless':
      for y in range(1, 8):
        self.tiles[8][y] = 'Tile'
      if self.tiles[8][8] == 'Wall Right':
        self.tiles[8][8] = 'Corner Outer'
      else:
        self.tiles[8][8] = 'Wall Top'
      if self.tiles[8][0] == 'Wall Right':
        self.tiles[8][0] = 'Corner Outer'
      else:
        self.tiles[8][0] = 'Wall Bottom'
    elif self.East != 'None':
      self.tiles[8][4] = self.East

  def extras(self, tileType) -> None: #Adds holes
    if self.roomType in ['Node', 'Boss']:
      return
    p = 0.0
    match tileType:
      case 'Hole':
        p = 0.16
      case 'Pillar':
        p = 0.05
    rng.seed = hash(self.hash + tileType)
    holesToAdd = rng.binomialvariate(n=49, p=p)
    while holesToAdd:
      rng.seed = hash(rng.seed)
      x = rng.randrange(1, 8)
      rng.seed = hash(rng.seed)
      y = rng.randrange(1, 8)
      if self.tiles[x][y] == 'Tile' and not [x, y] in [[1, 4], [4, 1], [4, 7], [7, 4]]:
        self.tiles[x][y] = tileType
        holesToAdd -= 1

  def buildRoom(self) -> None: #Builds the room. Needs to be run before perlin noise
    self.tiles = [['Tile' for i in range(9)] for j in range(9)]
    self.roomSides()
    self.extras('Hole')
    self.extras('Pillar')
    self.tileVars = [[0 for i in range(9)] for j in range(9)]

  def populateRoom(self) -> None: #Populates the room with enemies and stuff. Needs to be run after perlin noise
    self.traps = self.addTraps()
    self.enemies = self.addEnemies()
    self.currEnemies = self.enemies[:]

  def addChest(self, contents) -> None: #Adds a chest to a random location in the room
    rng.seed = hash(self.hash + 'chest' + 'x')
    x = rng.randrange(2, 8)
    rng.seed = hash(self.hash + 'chest' + 'y')
    y = rng.randrange(2, 8)
    if contents in ['Map', 'Compass']:
      self.tiles[x][y] = 'Chest'
    self.chest = [contents, x, y]

  def findEndLoc(self, startLoc, d) -> list[float, list[int]]: #Finds the end location of a trap given start location and direction
    hit = False
    endLoc = startLoc
    while not hit:
      if endLoc[0] >= 8 or endLoc[0] <= 0 or endLoc[1] >= 8 or endLoc[1] <= 0:
        return [length(startLoc, endLoc), d]
      if self.tiles[endLoc[0] + d[0]][endLoc[1] + d[1]] == 'Tile':
        endLoc = [endLoc[i] + d[i] for i in range(2)]
      else:
        hit = True

    return [length(startLoc, endLoc), d]

  def getLink(self, startLoc, endLoc) -> list[int]: #If the trap links to a tile it gives a tile
    shift = rng.randrange(1, int(length(startLoc, endLoc)))
    return [int(startLoc[i] + posNeg(endLoc[i] - startLoc[i])*shift) for i in range(2)]

  def addTrap(self, i) -> Trap: #Adds a singular trap to the traps list
    attempt = 0
    success = False
    while not success:
      i = 0 #Find a tile
      found = False
      while not found:
        rng.seed = hash(self.hash + str(i) + str(attempt) + 'x')
        x = rng.randrange(1, 8)
        rng.seed = hash(self.hash + str(i) + str(attempt) + 'y')
        y = rng.randrange(1, 8)
        if self.tiles[x][y] == 'Tile':
          startLoc = [x, y]
          found = True
        else:
          i += 1

      maxD = 0 #Find the best direction
      direction = [0, 1]
      for d in [[0, 1], [1, 0], [0, -1], [-1, 0]]:
        endLocStuff = self.findEndLoc([x, y], d)
        if endLocStuff[0] > maxD:
          maxD = endLocStuff[0]
          direction = endLocStuff[1]

      if maxD > 3: #Is the path good enough?
        success = True
      attempt += 1
      if attempt >= 10: #Saves time on bad rooms
        return 'Fail'
      
    toAdd = self.findEndLoc(startLoc, direction)
    endLoc = [int(startLoc[i] + toAdd[0]*toAdd[1][i]) for i in range(2)]
    heat = self.tileVars[startLoc[0]][startLoc[1]]
    rng.seed = hash(self.hash + str(attempt) + str(direction) + 'link')
    isLink = rng.binomialvariate(1, 0.3)
    if isLink:
      link = self.getLink(startLoc, endLoc)
      linkHeat = self.tileVars[link[0]][link[1]]
      return Trap(startLoc, endLoc, heat, link, linkHeat)
    else:
      return Trap(startLoc, endLoc, heat)
    
  def addTraps(self) -> list[Trap]: #Adds traps to the room
    if self.roomType == 'Node': #Node room is safe
      return []
    traps = []
    rng.seed = hash(self.hash + 'Trap')
    trapsToAdd = rng.binomialvariate(4, 0.5)
    if self.roomType == 'Boss':
      trapsToAdd += 4
    for i in range(trapsToAdd):
      trap = self.addTrap(i)
      if trap != 'Fail':
        traps.append(trap)
    return traps

  def addEnemies(self) -> tuple[Enemy]: #Adds the enemies to the game
    if self.roomType == 'Node':
      return ()
    return (Enemy([4.5, 4.5], [4.5, 4.5], self.tileVars[4][4]),)


  def enter(self) -> None: #On entering the room
    self.roomFound = True
    self.currEnemies = list(self.enemies)
    for enemy in self.currEnemies:
      enemy.enter()

  def checkOpenChest(self, player) -> None: #Opens a chest if the player tries to
    if self.tiles[self.chest[1]][self.chest[2]] == 'Chest' and not (px.btn(px.KEY_SPACE) or px.btn(px.GAMEPAD1_BUTTON_START)) and (px.btnp(px.KEY_Z) or px.btnp(px.GAMEPAD1_BUTTON_B)):
      locP = [int(player.loc[0]/16), int(player.loc[1]/16)]
      locC = self.chest[1:]
      if locP == locC:
        openChest = True
      elif locP[0] == locC[0] - 1 and locP[1] == locC[1] and player.face == 'East':
        openChest = True
      elif locP[0] == locC[0] + 1 and locP[1] == locC[1] and player.face == 'West':
        openChest = True
      elif locP[1] == locC[1] - 1 and locP[0] == locC[0] and player.face == 'North':
        openChest = True
      elif locP[1] == locC[1] + 1 and locP[0] == locC[0] and player.face == 'South':
        openChest = True
      else:
        openChest = False

      if openChest:
        self.tiles[locC[0]][locC[1]] = 'Open Chest'
        if self.chest[0] == 'Map':
          player.hasMap = True
        elif self.chest[0] == 'Compass':
          player.hasCompass = True
        else:
          player.keys += 1
        self.chest[0] = 'Open'

  def checkOpenDoor(self, player, roomAbove, maxKeys) -> None: #Opens the boss door if the player has the keys needed
      locP = [int(player.loc[0]/16), int(player.loc[1]/16)]
      if locP == [4, 7] and player.face == 'North' and player.keys >= int(maxKeys/3) and (px.btnp(px.KEY_Z) or px.btnp(px.GAMEPAD1_BUTTON_B)) and not (px.btn(px.KEY_SPACE) or px.btn(px.GAMEPAD1_BUTTON_START)):
        self.tiles[4][8] = 'Arch'
        roomAbove.tiles[4][0] = 'Arch'
        player.keys -= int(maxKeys/3)


  def drawTile(self, x, y, HEIGHT, layer, shift) -> None: #Draws a tile
    scale = HEIGHT/9/16 #Width of a pixel
    #      Initial shift|Location shift|Shift for room slide|Shift to fix pos
    locX = HEIGHT*7/9 + x*HEIGHT/9 - shift[0] + (scale/2 - 0.5)*16
    locY = HEIGHT     - y*HEIGHT/9 + shift[1] + (scale/2 - 0.5)*16 - HEIGHT/9
    match self.tileVars[x][y]:
      case 'Cold':
        img = 0
      case 'Warm':
        img = 1
      case 'Hot':
        img = 2
      case _:
        img = 1
        print('Warning: tile version not found')
    w = 16
    h = 16

    # Funny debug white dot - top left corner of tile
    # px.rect(HEIGHT*7/9 + x*HEIGHT/9 - shift[0], HEIGHT - y*HEIGHT/9 + shift[1], 1, 1, px.COLOR_WHITE)

    match layer:
      case 1: #Most of room
        match self.tiles[x][y]:
          case 'Tile':
            px.blt(locX, locY, img, 16, 0, w, h, scale=scale)
          case 'Hole':
            px.blt(locX, locY, img, 0, 0, w, h, scale=scale)
          case 'Pillar':
            px.blt(locX, locY, img, 32, 16, w, h, scale=scale)
          case 'Chest':
            px.blt(locX, locY, img, 16, 80, w, h, scale=scale)
          case 'Open Chest':
            px.blt(locX, locY, img, 32, 80, w, h, scale=scale)
          
          case 'Corner Inner':
            if x == y == 0:
              px.blt(locX, locY, img, 0, 16, -w, -h, scale=scale)
            elif x == 0 and y == 8:
              px.blt(locX, locY, img, 0, 16, -w, h, scale=scale)
            elif x == 8 and y == 0:
              px.blt(locX, locY, img, 0, 16, w, -h, scale=scale)
            elif x == y == 8:
              px.blt(locX, locY, img, 0, 16, w, h, scale=scale)
          
          case 'Corner Outer':
            if x == 0 and y == 0:
              px.blt(locX, locY, img, 16, 16, -w, -h, scale=scale)
            elif x == 8 and y == 0:
              px.blt(locX, locY, img, 16, 16, w, h, scale=scale, rotate=90)
            elif x == 0 and y == 8:
              px.blt(locX, locY, img, 16, 16, w, h, scale=scale, rotate=270)
            else:
              px.blt(locX, locY, img, 16, 16, w, h, scale=scale)
          
          case 'Wall Top':
            px.blt(locX, locY, img, 48, 0, w, h, scale=scale)
          case 'Wall Bottom':
            px.blt(locX, locY, img, 48, 0, w, -h, scale=scale)
          case 'Wall Left':
            px.blt(locX, locY, img, 48, 0, w, h, scale=scale, rotate=270)
          case 'Wall Right':
            px.blt(locX, locY, img, 48, 0, w, h, scale=scale, rotate=90)

      case 3: #Pillar
        match self.tiles[x][y]:
          case 'Pillar':
            px.blt(locX, locY - HEIGHT/9, img, 48, 16, w, h, px.COLOR_BLACK, scale=scale) #For top bit of the pillar

      case 4: #Doors
        match self.tiles[x][y]:
          case 'Arch' | 'Boss Door' | 'Self Locking Door':
            if self.tiles[x][y] == 'Arch':
              u, v = 0, 32
            else:
              u, v = 16, 32
            if y == 8:
              px.blt(locX, locY, img, u, v, w, h, px.COLOR_NAVY, scale=scale)
            elif y == 0:
              px.blt(locX, locY, img, u, v, w, h, px.COLOR_NAVY, scale=scale, rotate=180)
            elif x == 0:
              px.blt(locX, locY, img, u, v, w, h, px.COLOR_NAVY, scale=scale, rotate=270)
            elif x == 8:
              px.blt(locX, locY, img, u, v, w, h, px.COLOR_NAVY, scale=scale, rotate=90)

  def update(self, player, roomAbove, maxKeys, currRoom=False) -> None:
    if self.location == [0, 2]:
      pass

    if self.currEnemies == []:
      if self.chest[0] != 'None' and not self.tiles[self.chest[1]][self.chest[2]] in ['Chest', 'Open Chest']:
        self.tiles[self.chest[1]][self.chest[2]] = 'Chest'

    self.checkOpenChest(player)

    if self.roomType == 'Node':
      self.checkOpenDoor(player, roomAbove, maxKeys)

    for trap in self.traps:
      trap.update(player, self.enemies)
    
    if currRoom:
      for enemy in self.currEnemies:
        enemy.update(player, self.tiles, self.tileVars, self.traps)
        if enemy.health == 0:
          self.currEnemies.remove(enemy)

  def draw(self, HEIGHT, shift, layer) -> None:
    for x in range(9):
      for y in range(9):
        self.drawTile(x, y, HEIGHT, layer, shift)

    for trap in self.traps:
      trap.draw(HEIGHT, layer, shift)

    for enemy in self.currEnemies:
      enemy.draw(HEIGHT, layer, shift)
