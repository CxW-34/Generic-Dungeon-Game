# Generic Dungeon Game - Trap Class
# Created - 30/11/2026
# Owner - Xia34_
# Last updated - 18/12/2026

# Imports
import pyxel as px
from sharedFunctions import length

class Trap:
  def __init__(self, startLoc, endLoc, heat, linkLoc=None, linkHeat=None):
    self.startLoc = startLoc
    self.endLoc = endLoc
    self.linkLoc = linkLoc
    self.loc = startLoc
    self.heat = heat
    self.linkHeat = linkHeat
    self.cycle = 0
    self.maxCycle = length([endLoc[i] - startLoc[i] for i in range(2)])*16
    self.direction = [self.endLoc[i] - self.startLoc[i] for i in range(2)]
    self.currDirection = self.direction

  def updateCycle(self, player, enemies) -> None: #Updates the timestamp in the cycle of the trap (Activate, max, wait, deactivate, min)
    if self.linkLoc == None or self.cycle != 0:
      self.cycle += 1

    if self.cycle == 0:
      if self.linkLoc == None:
        self.cycle += 1
      elif length(self.linkLoc, [(player.loc[i] - 8)/16 for i in range(2)]) < 0.75:
        self.cycle += 1
      else:
        for enemy in enemies:
          if length(self.linkLoc, [(enemy.loc[i] - 0.5) for i in range(2)]) < 0.75:
            self.cycle += 1
            break
      

    if self.cycle >= self.maxCycle + 36:
      self.cycle = -self.maxCycle*2 - 18

  def updateLoc(self) -> None: #Updates the location based on time in the cycle
    if self.cycle <= -18:
      #           start pos          interpolate between start and end locations
      self.loc = [self.startLoc[i] + (self.startLoc[i] - self.endLoc[i])*(self.cycle+18)/2/self.maxCycle for i in range(2)]
      self.currDirection = [-self.direction[i] for i in range(2)]
    elif self.cycle <= 0:
      self.loc = self.startLoc
      self.currDirection = [0, 0]
    elif self.cycle <= self.maxCycle:
      self.loc = [self.startLoc[i] + (self.endLoc[i] - self.startLoc[i])*self.cycle/self.maxCycle for i in range(2)]
      self.currDirection = self.direction
    else:
      self.loc = self.endLoc
      self.currDirection = [0, 0]


  def update(self, player, enemies) -> None:
    self.updateCycle(player, enemies)
    self.updateLoc()
    
  def draw(self, HEIGHT, layer, shift) -> None:
    w = 16
    h = 16
    
    if layer == 1 and self.linkLoc != None:
      match self.linkHeat:
        case 'Cold':
          img = 0
        case 'Warm':
          img = 1
        case 'Hot':
          img = 2
        case _:
          img = 1
      scale = HEIGHT/9/16
      x = self.linkLoc[0]
      y = self.linkLoc[1]
      locX = HEIGHT*7/9 + x*HEIGHT/9 - shift[0] + (scale/2 - 0.5)*16
      locY = HEIGHT     - y*HEIGHT/9 + shift[1] + (scale/2 - 0.5)*16 - HEIGHT/9
      px.blt(locX, locY, img, 32, 0, w, h, scale=scale)
    
    if layer != 2:
      return
    match self.heat:
      case 'Cold':
        img = 0
      case 'Warm':
        img = 1
      case 'Hot':
        img = 2
      case _:
        img = 1
        print('Warning: trap version not found')
    
    scale = HEIGHT/9/16
    x = self.loc[0]
    y = self.loc[1]
    locX = HEIGHT*7/9 + x*HEIGHT/9 - shift[0] + (scale/2 - 0.5)*16
    locY = HEIGHT     - y*HEIGHT/9 + shift[1] + (scale/2 - 0.5)*16 - HEIGHT/9
    if self.cycle%16 < 9:
      u = 48
    else:
      u = 64
    px.blt(locX, locY, img, u, 80, w, h, px.COLOR_BLACK, scale=scale)
