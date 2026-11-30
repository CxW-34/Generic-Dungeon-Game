# Generic Dungeon Game - Trap Class
# Created - 30/11/2026
# Owner - Xia34_
# Last updated - 30/11/2026

import pyxel as px
from sharedFunctions import length

class Trap:
  def init(self, startLoc, endLoc, heat, linkLoc=None):
    self.startLoc = startLoc
    self.endLoc = endLoc
    self.linkLoc = linkLoc
    self.currLoc = startLoc
    self.heat = heat
    self.cycle = 0
    self.maxCycle = length([endLoc[i] - startLoc[i] for i in range(2)])*16

  def updateCycle(self, player) -> None: #Updates the timestamp in the cycle of the trap (Activate, max, wait, deactivate, min)
    if self.linkLoc == None or self.cycle != 1:
      self.cycle += 1

    if self.cycle == 0 and self.linkLoc in [[int(player.location[i]/16) for i in range(2)], None]:
      self.cycle += 1

    if self.cycle > self.maxCycle + 36:
      self.cycle = -self.maxCycle*2 - 18


  def updateLoc(self) -> None: #Updates the location based on time in the cycle
    if self.cycle <= -18:
      #           start pos          interpolate between start and end locations
      self.pos = [self.startLoc[i] + (self.endLoc[i] - self.startLoc[i]) * (self.cycle - self.maxCycle*2 - 18) for i in range(2)]
    elif self.cycle <= 0:
      self.pos = self.startLoc
    elif self.cycle <= self.maxCycle:
      self.pos = [self.startLoc[i] + (self.endLoc[i] - self.startLoc[i])*self.cycle for i in range(2)]
    else:
      self.pos = self.maxPos


  def update(self, player) -> None:
    self.updateCycle(player)
    self.updateLoc()
    
  def draw(self, HEIGHT, layer, shift) -> None:
    if layer != 3:
      return
    scale = HEIGHT/9/16
    x = self.pos[0]
    y = self.pos[1]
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
        print('Warning: trap version not found')
    w = 16
    h = 16
    px.blt(locX, locY, img, 16, 0, w, h, px.COLOR_BLACK, scale=scale)
