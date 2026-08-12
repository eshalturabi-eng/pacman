import pygame
from pacman_board import board, resetBoard
from pacman_anim import *
import random
from astar import *
import time

pygame.init()

screen = pygame.display.set_mode((560,720))

pygame.display.set_caption("Pac-Man")

red = (255, 0, 0)
blue = (0, 0, 255)
darkBlue = (0, 0, 139)
yellow = (255, 255, 0)
green = (0, 255, 0)
black = (0, 0, 0)
white = (255, 255, 255)
lightGray = (211, 211, 211)
darkGray = (169, 169, 169)

# grid square dimensions
width = 20
height = 20
pellets = 246
level = 0
enemySpeed = 2

buttonTouch = False

status = "menu"
moveTime2 = 60
moveTime3 = 90
moveTime4 = 120
power = False
FPS = 60

boundRows = [0, 1, 2, 34, 35]
spaceCols = [0, 1, 2, 3, 4, 23, 24, 25, 26, 27]
spaceRows = [13, 14, 15, 19, 20, 21]
target = ()
targetStatus1 = False
targetStatus2 = False
targetStatus3 = False
targetStatus4 = False

menuSoundStart = 0
winSoundStart = 0
loseSoundStart = 0

oppositeDirections = {"U":"D", "R":"L", "D":"U", "L":"R"}

def outBoundsCheck(row, col):
    if board[row][col] == 5:
        return True
    if row < 0  or row >= len(board) or col < 0 or col >= len(board[0]):
        return True
    #  door cells                          empty cols (L) or empty cols (R),    empty rows (top)  or empty rows (bottom),  empty space (top/bottom),   enemy spawn box 
    if (row == 15 and 13 <= col <= 14):
        return True
    if col in spaceCols and row in spaceRows: 
        return True
    if row in boundRows:
        return True
    if (11 <= col <= 16 and 16 <= row <= 18):
        return True
    else:
        return False
        
class Player():
    def __init__(self):
        self.sprite = pygame.image.load('pacman_sheet.png').convert_alpha()
        self.image = pygame.transform.scale(self.sprite, (15, 15))

        self.ss = spritesheet('pacman_sheet.png')
        self.images = self.ss.images_at([(0, 0, 64, 70),(64, 0, 64,70),(128, 0, 64, 70),(192, 0, 64, 70)])
        self.images = [pygame.transform.scale(image, (15,16)) for image in self.images]
        self.original_images = self.images[:]
        self.frame = 0
        self.animTimer = 10
        
        self.direction = ""
        self.nextDirection = ""
        self.lastDirection = ""
        
        self.speed = 2 # be a factor of 20

        self.x = 20   # ( top = col. 1)
        self.y = 80   # ( left = row 4)

        self.points = 0
        self.lives = 3

        self.col = self.x // width 
        self.row = self.y // height
        self.targetCol = 0
        self.targetRow = 0

        self.powerTime = 275
        self.fruit = False
        self.fruitTime = 300
        self.out = False

        self.powerSound = pygame.mixer.Sound('pacman_powerup.wav')
        self.powerSound.set_volume(0)#(0.25)
        self.fruitSound = pygame.mixer.Sound('pacman_fruit.wav')
        self.fruitSound.set_volume(0)#(0.4)
        self.wakaSound = pygame.mixer.Sound('pacman_waka.wav')
        self.wakaSound.set_volume(0)#(0.2)

        self.width, self.height = self.image.get_size()

    def move(self):
        global power, pellets
        if self.x%20 == 0 and self.y%20 == 0 and self.direction != "":
            self.wakaSound.play()
        # map edges
        if self.fruit == True:
            if self.col <= 0:
                self.x = 26 * width
            if self.col >= 27:
                self.x = 1 * width
            if self.row <= 1:
                self.y = 34 * height
            if self.row >= 35:
                self.y = 2 * height
        else:
            if self.col < 0 and self.row == 17:
                self.x = 26 * width
                self.y = 17 * height
            if self.col == 26 and self.row == 17:
                self.x = 0 
                self.y = 17 * height
            
        # wall detection
        if self.fruit == False and board[self.row][self.col] != 2:
            if self.x % 20 == 0 and self.y % 20 == 0:
                if self.nextDirection == "U":
                    if board[self.row - 1][self.col] != 2:
                        self.direction = self.nextDirection
                if self.nextDirection == "R":
                    if board[self.row][self.col + 1] != 2:
                        self.direction = self.nextDirection
                if self.nextDirection == "D":
                    if board[self.row + 1][self.col] != 2:
                        self.direction = self.nextDirection
                if self.nextDirection == "L":
                    if board[self.row][self.col - 1] != 2:
                        self.direction = self.nextDirection

                if self.direction == "U":
                    if board[self.row - 1][self.col] == 2:
                        self.direction = ""
                if self.direction == "R":
                    if board[self.row][self.col + 1] == 2:
                        self.direction = ""
                if self.direction == "D":
                    if board[self.row + 1][self.col] == 2:
                        self.direction = ""
                if self.direction == "L":
                    if board[self.row][self.col - 1] == 2:
                        self.direction = ""
        else:
            if self.x % 20 == 0 and self.y % 20 == 0:
                if self.nextDirection == "U":
                    if self.row > 1:
                        self.direction = self.nextDirection
                    else:
                        self.row = 36
                        self.direction = self.nextDirection
                if self.nextDirection == "R":
                    if self.col < 28:
                        self.direction = self.nextDirection
                    else:
                        self.col = 1 
                        self.direction = self.nextDirection
                if self.nextDirection == "D":
                    if self.row < 36:
                        self.direction = self.nextDirection
                    else:
                        self.row = 1
                        self.direction = self.nextDirection
                if self.nextDirection == "L":
                    if self.col > 1:
                        self.direction = self.nextDirection
                    else:
                        self.col = 28
                        self.direction = self.nextDirection
        # movement and rotation

        if self.direction == "U":
            self.y -= self.speed
            
        if self.direction == "R":
            self.x += self.speed
            
        if self.direction == "D":
            self.y += self.speed
           
        if self.direction == "L":
            self.x -= self.speed
            
        if self.lastDirection != self.direction and self.direction != "":
            direct = ["R", "U", "L", "D"].index(self.direction)
            self.images = [pygame.transform.scale(pygame.transform.rotate(image, 90*direct), (15, 16))for image in self.original_images]
            self.lastDirection = self.direction

        self.col = self.x // width 
        self.row = self.y // height
        self.out = outBoundsCheck(self.row, self.col) #returns if player is inaccessible (self.out=True)
        # pellet collision (246)
        if not self.out and board[self.row][self.col] == 1:
            x = (self.col * width) 
            y = (self.row * height) 
            self.points += 1
            pellets -= 1
            board[self.row][self.col] = 0
            
        # powerup effect
        if self.x % 4 == 0 and self.y % 4 == 0:
            if not self.out and board[self.row][self.col] == 3:
                board[self.row][self.col] = 0
                if self.fruit == False and power == False:
                    power = True
                    self.powerSound.play()
                    self.targetRow = self.row
                    self.targetCol = self.col
                    self.points += 5
                    self.speed = 4
                else:
                    self.points += 1

        if power == True:
            self.powerTime -= 1
            if self.powerTime <= 0:
                power = False
                self.speed = 2
                self.powerTime = 275
        else:
            self.speed = 2
            
        # fruit effect
        if not self.out and board[self.row][self.col] == 4:
            board[self.row][self.col] = 0
            self.points += 1
            if power == False and self.fruit == False:
                self.fruit = True
                self.fruitSound.play()
                
        if self.fruit == True:
            self.fruitTime -= 1
            self.targetRow = self.row
            self.targetCol = self.col
            if self.fruitTime <= 0:
                self.fruitTime = 0
                if not self.out and board[self.row][self.col] != 2 and self.x%20==0 and self.y%20==0:
                        self.fruit = False
                        self.fruitTime = 360
        

    def draw(self):
        global status
        if status == "play":
            #screen.blit(self.image, (self.x, self.y))
            #pacman_anim.animationRun()
            if power == True:
                self.animTimer -= 8
            else:
                self.animTimer -= 4
            if self.animTimer <= 0:
                self.frame += 1
                self.animTimer = 10
                if self.frame >= 4:
                    self.frame = 0
            screen.blit(self.images[self.frame], (self.x,self.y))

    def statusUpd(self):
        global status, pellets, level
        if pellets <= 0:
            status = "win"

        if self.lives <= 0:
            status = "loss"

class Enemy():
    def __init__(self, sprite):
        global enemySpeed
        self.sprite = pygame.image.load(sprite)
        self.image = pygame.transform.scale(self.sprite, (15, 15))
        self.x = 260
        self.y = 340 
        self.speed = enemySpeed
        self.path = []
        self.pathNext = 0
        self.timer = 10
        self.width, self.height = self.image.get_size()
        self.targets = []
        self.row = self.y // height
        self.col = self.x // width
        self.debug = False
        self.lastDirection = None
        self.direction = None
        self.enemySound = pygame.mixer.Sound('pacman_enemy.wav')
        self.enemySound.set_volume(0)#(0.4)
        self.exiting = False
        
        
    def pathUpdate(self, target_pos, start = None):
        if not start:
            start = (self.y // height, self.x // width)
        end = target_pos
        path = astar(board, start, end)
        if path:
            self.path = path
            self.pathNext = 1
        else:
            self.path = []
            self.pathNext = 0
            #print(start, end, board[start[0]][start[1]])
        if self.debug:
            print(self.path)
    def move(self):
        global power
        if self.y%20 ==0 and self.x %20 == 0:
            self.row = self.y // height
            self.col = self.x // width

        #spawn : if in spawn box:
        if 18 >= self.row >= 15 and 16 >= self.col >= 11:
            self.timer -= 1
            self.target = (14, 12)
            if self.timer <= 0:
                self.exiting = True
                self.y -= self.speed
            #door
            if self.x %20 == 0 and self.y %20 == 0:
                if self.col == 14 or self.col == 13:
                    if self.row == 17 and self.exiting:
                        board[self.row - 2][self.col] = 5
        
        #movement to follow path
        elif self.path and self.pathNext < len(self.path):
            row, col = self.path[self.pathNext]
            target_x = col * width
            target_y = row * height
            
            if self.x < target_x:
                self.image = pygame.transform.scale(pygame.transform.flip(self.sprite, True, False), (15, 15))
                self.x += self.speed
            elif self.x > target_x:
                self.image = pygame.transform.scale(self.sprite, (15, 15))
                self.x -= self.speed

            if self.y < target_y:
                self.y += self.speed
            elif self.y > target_y:
                self.y -= self.speed

            if abs(self.x - target_x) <= self.speed and abs(self.y - target_y) <= self.speed:
                self.x = target_x
                self.y = target_y
                self.pathNext += 1
        else:
            self.pathUpdate(self.target)
        if self.exiting:
            if self.row == 14 and self.y %20 == 0:
                board[self.row + 1][self.col] = 2
                self.exiting = False
        #getting out of portals
        if self.row == 17 and (self.col == 0 or self.col == 27):
            if self.direction in oppositeDirections:
                self.direction = oppositeDirections[self.direction]

    def draw(self):
        self.spawnTime = 20
        if status == "play":
            screen.blit(self.image, (self.x, self.y))

    def collisions(self, player):
        global power

        if self.x + self.width >= player.x and self.x <= player.x + player.width:
            if self.y + self.height >= player.y and self.y <= player.y + player.height:
                if power == False:
                    if status == "play":
                        player.lives -= 1
                        #(self.x, self.y) = (260, 340)
                        (player.x, player.y) = (20, 80)
                        player.direction = ""
                        player.nextDirection = ""
                        self.timer = 30
                        self.path = []
                        self.pathNext = 0
                if power == True:
                    self.enemySound.play()
                    player.points += 10
                    (self.x, self.y) = (260, 340)
                    self.path = []
                    self.pathNext = 0
                    self.timer = 50

class Fruit():
    def __init__(self):
        self.sprite = pygame.image.load("cherry.png")
        self.image = pygame.transform.scale(self.sprite, (20, 20))
        self.column = -100
        self.row = 0
        self.positions = []
        self.lastPellets = pellets
        self.lastLives = player.lives
        self.fruitStatus = False
    def draw(self, x, y):
        screen.blit(self.image, (x, y))
    def randomPos(self):
        global board, pellets
        self.positions = []
        if pellets <= 240 or player.lives < 3:
            for row in range(len(board)):
                for column in range(len(board[row])):
                    self.fruitStatus = outBoundsCheck(row, column)
                    if (board[row][column] == 0 or board[row][column] == 1) and self.fruitStatus == False: # for all empty spaces or pellets, if fruit not inaccessible:
                        self.positions.append((row, column)) # add to list of possible positions 
        
        if self.lastPellets - pellets >= 7 or self.lastLives - player.lives >= 1:
            if self.positions:
                fruit_pos = random.choice(self.positions)
                self.row, self.column = fruit_pos
                if board[self.row][self.column] == 1:
                    pellets -= 1
                board[self.row][self.column] = 4
                self.lastPellets = pellets
                self.lastLives = player.lives
player = Player()          
enemy1 = Enemy("blinky.png")
enemy1.debug = False
enemy2 = Enemy("inky.png")
enemy3 = Enemy("pinky.png")
enemy4 = Enemy("clyde.png")
fruit = Fruit()

def drawBoard():
    global dots, board, width, height, status, level, buttonTouch, winSoundStart, loseSoundStart
    if status == "play":
        for row in range(len(board)):
            for column in range(len(board[row])):
                x = (column * width) 
                y = (row * height) 
                pygame.draw.rect(screen, black, (x, y, 560, 720))
                if board[row][column] == 1:
                    pygame.draw.circle(screen, yellow, (x + width//2, y + height//2), 5)
                    
                if board[row][column] == 2:
                    if player.fruit == False:
                        pygame.draw.rect(screen, blue, (x, y, width, height))
                    else:
                        pygame.draw.rect(screen, darkBlue, (x, y, width, height))

                if board[row][column] == 3:
                    pygame.draw.circle(screen, yellow, (x + width//2, y + height//2), 9)

                if board[row][column] == 4:
                    fruit.draw((x + width//2) - 10, (y + height//2) - 10)
                
    if status == "win": # victory / level-up
        winSound = pygame.mixer.Sound('pacman_win.wav')
        winSound.set_volume(0)#(0.4)
        if time.time() > winSoundStart + 20:
            winSound.play()
            winSoundStart = time.time()
        pygame.draw.rect(screen, black, (width, height, 560, 720))
        winFont = pygame.font.SysFont('Corbel', 70)
        victoryText = winFont.render('Level ' + str(level) + ' Complete!', True, blue)
        screen.blit(victoryText, (75, 200))
        #button in main loop

    if status == "loss": # lose / restart menu
        loseSound = pygame.mixer.Sound('pacman_loss.wav')
        loseSound.set_volume(0)#(0.4)
        if time.time() > loseSoundStart + 20:
            loseSound.play()
            loseSoundStart = time.time()
        pygame.draw.rect(screen, black, (width, height, 560, 720))
        font = pygame.font.SysFont('Corbel', 70)
        lossText = font.render('Level ' + str(level) + ' Failed!', True, red)
        screen.blit(lossText, (120, 200))

    if status == "end": # completed game: return to menu
        pygame.draw.rect(screen, black, (width, height, 560, 720))
        winFont = pygame.font.SysFont('Corbel', 70)
        victoryText = winFont.render('Game Complete!', True, blue)
        screen.blit(victoryText, (100, 200))
        

    mouse_x, mouse_y = pygame.mouse.get_pos()
    if 145 <= mouse_x <= 420 and 400 <= mouse_y <= 460:
        buttonTouch = True
    else:
        buttonTouch = False

def gameStart():
    global moveTime2, moveTime3, pellets, power, level, enemySpeed, board
    pellets = 246
    player.points = 0
    player.lives = 3
    power = False
    player.fruit = False
    (player.x, player.y) = (20, 80)
    player.direction = ""
    player.nextDirection = ""
    (enemy1.x, enemy1.y) = (260,340)
    enemy1.path = []
    (enemy2.x, enemy2.y) = (280, 340)
    enemy2.path = []
    enemySpeed = 2
    moveTime2 = 60
    if level < 3:
        board = resetBoard(1)
    else:
        board = resetBoard(2)
    
    if level > 1:
        (enemy3.x, enemy3.y) = (260, 360)
        enemy3.path = []
        moveTime3 = 60
    if level > 3:
        (enemy4.x, enemy4.y) = (280, 360)
        enemy4.path = []
        moveTime4 = 90
    
def mainMenu():
    global status, buttonTouch, menuSoundStart, level
    status = "menu"
    level = 0
    pygame.draw.rect(screen, black, (width, height, 560, 720))
    menuFont1 = pygame.font.SysFont('Corbel', 40)
    menuText1 = menuFont1.render('Welcome To', True, blue)
    screen.blit(menuText1, (200, 150))
    menuFont2 = pygame.font.SysFont('Corbel', 90)
    menuText2 = menuFont2.render('Pac-Man!', True, yellow)
    screen.blit(menuText2, (145, 280))
    
    menuSound = pygame.mixer.Sound('pacman_start.wav')
    menuSound.set_volume(0)#(0.4)
    if time.time() > menuSoundStart + 20:
        menuSound.play()
        menuSoundStart = time.time()
    #button in main loop

    mouse_x, mouse_y = pygame.mouse.get_pos()
    if 145 <= mouse_x <= 420 and 400 <= mouse_y <= 460:
        buttonTouch = True
    else:
        buttonTouch = False
        
def getOpenSpaces(row, col):
    openSpaces = []
    if not outBoundsCheck(row, col):
        out = [2,5]
        if row -1 >= 0 and not board[row-1][col] in out:
            openSpaces.append("U")
        if row +1 < len(board) and not board[row+1][col] in out:
            openSpaces.append("D")
        if col - 1 >= 0 and not board[row][col-1] in out:
            openSpaces.append("L")
        if col +1 < len(board[0]) and not board[row][col+1] in out:
            openSpaces.append("R")
    return openSpaces

def targetMove(row, col, targetStatus, enemy):
    global target, targetStatus1, targetStatus2, targetStatus3, targetStatus4
    direct = ""
    targetStatus = outBoundsCheck(row, col) #returns if target is out (status = True)
    while targetStatus == True or board[row][col] == 2 or direct:
        if enemy.row > row or direct == "U":
            row += 1
        if enemy.col > col or direct == "R":
            col += 1
        if enemy.row < row or direct == "D":
            row -= 1
        if enemy.col < col or direct == "L":
            col -= 1
        if enemy.col == col and enemy.row == row:
            openSpaces = random.choice(getOpenSpaces(enemy.row, enemy.col))
            if openSpaces:
                direct = openSpaces
            else:
                direct = ""
        if not targetStatus and board[row][col] != 2:
            direct = ""
        targetStatus = outBoundsCheck(row, col)
    # move closer to enemy until valid square
    else:
        if col < 0 or col > 27 or row < 0 or row > 35 or board[row][col] == 2:
            if enemy.direction == "U":
                row -= 1
            if enemy.direction == "R":
                col += 1
            if enemy.direction == "D":
                row += 1
            if enemy.direction == "L":
                col -= 1
    target = (row, col)

def atIntersection(row, col):
    if len(getOpenSpaces(row, col)) >= 3:
        return True
    return False
def nearestIntersection(enemy):
    target = (enemy.y//20, enemy.x//20)
    (target_row, target_col) = target
    openSpaces = getOpenSpaces(target_row, target_col)
    targetDirection = ""
    if len(openSpaces) > 1:
        if enemy.lastDirection:
            if oppositeDirections[enemy.lastDirection] in openSpaces:
                openSpaces.remove(oppositeDirections[enemy.lastDirection])
        if abs(target_col - player.col) > abs(target_row - player.row):
            if player.col < target_col and "L" in openSpaces:
                openSpaces.remove("L")
            if player.col > target_col and "R" in openSpaces:
                openSpaces.remove("R")
        elif abs(target_col - player.col) < abs(target_row - player.row):
            if player.row < target_row and "U" in openSpaces:
                openSpaces.remove("U")
            if player.row > target_row and "D" in openSpaces:
                openSpaces.remove("D")
        enemy.direction = targetDirection = random.choice(openSpaces) # direction of moving target
        if targetDirection == "U":
            target = (target_row - 1, target_col)
        elif targetDirection == "D":
            target = (target_row + 1, target_col)
        elif targetDirection == "L":
            target = (target_row, target_col - 1)
        elif targetDirection == "R":
            target = (target_row, target_col + 1)
    else:
        print("No Space", openSpaces, target_row, target_col)
        return (target_row, target_col), enemy.lastDirection or "U", enemy.lastDirection or "U"
    print(enemy.direction, enemy.path)

    def moveAway(targetDirection): # handles L intersections
        openSpaces = getOpenSpaces(target_row, target_col)
        if oppositeDirections[targetDirection] in openSpaces and len(openSpaces) > 1:
            openSpaces.remove(oppositeDirections[targetDirection])
        targetDirection = random.choice(openSpaces)
        return targetDirection
    start_row, start_col = target_row, target_col
    try:
        
        while True:
            if atIntersection(target_row, target_col) and (target_row, target_col) != (start_row, start_col):
                break
            if targetDirection == "U":
                if outBoundsCheck(target_row-1, target_col):
                    break # can't go further this way — bail with current target_row/col
                    # handles L intersections while moving target to nearest intersection
                    # "cant move further, and this isn't an intersection"
                if board[target_row-1][target_col] == 2: # already confirmed inbounds above
                    targetDirection = moveAway(targetDirection)
                else:
                    target_row -= 1
            elif targetDirection == "D":
                if outBoundsCheck(target_row+1, target_col):
                    break
                if board[target_row+1][target_col] == 2:
                    targetDirection = moveAway(targetDirection)
                else:
                    target_row += 1
            elif targetDirection == "R":
                if outBoundsCheck(target_row, target_col+1):
                    break
                if board[target_row][target_col+1] == 2:
                    targetDirection = moveAway(targetDirection)
                else:
                    target_col += 1
            elif targetDirection == "L":
                if outBoundsCheck(target_row, target_col-1):
                    break
                if board[target_row][target_col-1] == 2:
                    targetDirection = moveAway(targetDirection)
                else:
                    target_col -= 1
    except Exception as e: 
        print("Failed to find path")
        print((start_row, start_col), (target_row, target_col), targetDirection, "error")
        print (e)
    target = (target_row,target_col)
    return target, enemy.direction, targetDirection
    
clock = pygame.time.Clock()
run = True
while run:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            print(nearestIntersection(enemy1), enemy1.path, (enemy1.x, enemy1.y))
            if status != "play" and buttonTouch == True:
                if status != "loss" and status != "end":
                    status = "play"
                    level += 1
                    gameStart()
                else:
                    status = "menu"
        
    if status == "menu":
        mainMenu()
    else:
        screen.fill(black)
        drawBoard()

    if level == 4 and status == "win":
        status = "end"
    
    #next level button
    mouse_x, mouse_y = pygame.mouse.get_pos()
    font = pygame.font.SysFont('Corbel', 35)
    scoreText = font.render('Score: ' + str(player.points), True, yellow)
    if status != "play":
        if status != "menu":
            screen.blit(scoreText, (233, 300))
        if buttonTouch == True:
            buttonColor = darkGray
        else:
            buttonColor = lightGray
        buttonFont = pygame.font.SysFont('Corbel', 50)
        pygame.draw.rect(screen, buttonColor, (145, 400, 275, 60))
        if status == "loss" or status == "end":
            buttonText = buttonFont.render('Back to Menu', True, red)
            screen.blit(buttonText, (170, 415))
        else:
            buttonText = buttonFont.render('Play Level ' + str(level + 1), True, red)
            screen.blit(buttonText, (180, 415))
        
    else:
        screen.blit(scoreText, (20, 20))

        livesText = font.render('Lives: ' + str(player.lives), True, red)
        screen.blit(livesText, (440, 20))

        if power or player.fruit:
            if power:
                powerText = font.render('Power Time: ' + str(player.powerTime//15), True, green)
            if player.fruit:
                powerText = font.render('Power Time: ' + str(player.fruitTime//15), True, green)
                    
            screen.blit(powerText, (200, 20))            
        
        player.move()
        player.draw()
        player.statusUpd()


        # player movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]: 
            player.nextDirection = "U"
        if keys[pygame.K_a]:
            player.nextDirection = "L"
        if keys[pygame.K_s]:
            player.nextDirection = "D"
        if keys[pygame.K_d]:
            player.nextDirection = "R"
        
        enemy1.move()
        if enemy1.x % 20 == 0 and enemy1.y % 20 == 0:
            if power == True:
                current = enemy1.y // 20, enemy1.x // 20
                if not enemy1.exiting:
                    if atIntersection(enemy1.y // 20, enemy1.x // 20) == True:
                        target1, direction, enemy1.lastDirection = nearestIntersection(enemy1)
                        enemy1.direction = direction
                        start = [enemy1.y//20, enemy1.x//20]
                        enemy1.pathNext = 1
                        out = [2,5]
                        print(start, direction)
                        if enemy1.x % 20 == 0 and enemy1.y % 20 == 0:
                            if direction == "U" and not board[enemy1.row-1][enemy1.col] in out and board[enemy1.row-1][enemy1.col] >= 0: 
                                start[0] -= 1
                            if direction == "D" and not board[enemy1.row+1][enemy1.col] in out and board[enemy1.row+1][enemy1.col] < len(board):
                                start[0] += 1
                            if direction == "R" and not board[enemy1.row][enemy1.col+1] in out and board[enemy1.row][enemy1.col+1] < len(board[0]):
                                start[1] += 1
                            if direction == "L" and not board[enemy1.row][enemy1.col-1] in out and board[enemy1.row][enemy1.col-1] >= 0:
                                start[1] -= 1
                        print("after", start)
                        current = start
                        enemy1.pathUpdate(target1, current) #update at intersection and moved start = read 2x
                    
            elif player.fruit == True:
                targetMove(player.row, player.col, targetStatus1, enemy1)
                enemy1.pathUpdate(target)
                
            else:
                target = (player.row, player.col)
                enemy1.pathUpdate(target)

        moveTime2 -= 1
        if moveTime2 <= 0:
            enemy2.move()
            moveTime2 = 0
        if enemy2.x % 20 == 0 and enemy2.y % 20 == 0:
            if enemy2.col == enemy1.col and enemy2.row == enemy1.row:
                enemy2.speed = 0
            else:
                enemy2.speed = enemySpeed
            if power == True:
                current = enemy2.y // 20, enemy2.x // 20
                if not enemy2.exiting:
                    if atIntersection(enemy2.y // 20, enemy2.x // 20) == True:
                        target2, direction, enemy2.lastDirection = nearestIntersection(enemy2)
                        enemy2.direction = direction
                        start = [enemy2.y//20, enemy2.x//20]
                        enemy2.pathNext = 1
                        out = [2,5]
                        if enemy2.x % 20 == 0 and enemy2.y % 20 == 0:
                            if direction == "U" and enemy2.row-1 >= 0 and not board[enemy2.row-1][enemy2.col] in out: 
                                start[0] -= 1
                            if direction == "D" and enemy2.row+1 < len(board) and not board[enemy2.row+1][enemy2.col] in out:
                                start[0] += 1
                            if direction == "R" and enemy2.col+1 < len(board[0]) and not board[enemy2.row][enemy2.col+1] in out:
                                start[1] += 1
                            if direction == "L" and enemy2.col-1 >= 0 and not board[enemy2.row][enemy2.col-1] in out:
                                start[1] -= 1
                        current = start
                        enemy2.pathUpdate(target2, current)
                '''target_row = len(board) - 1 - player.targetRow
                target_col = len(board[0]) - 1 - player.targetCol
                target = (target_row, target_col)
                targetMove(target_row, target_col, targetStatus2, enemy2)'''
            elif player.fruit == True:
                targetMove(player.row, player.col, targetStatus2, enemy2)
                enemy2.pathUpdate(target)
            else:
                if player.direction != "":
                    if player.direction == "U":
                        target = (player.row - 2, player.col)
                    if player.direction == "R":
                        target = (player.row, player.col + 2)
                    if player.direction == "D":
                        target = (player.row + 2, player.col)
                    if player.direction == "L":
                        target = (player.row, player.col - 2)
                        
                    target_row, target_col = target
                    targetMove(target_row, target_col, targetStatus2, enemy2)
                enemy2.pathUpdate(target)
            
        if level > 1:
            enemy3.draw()
            moveTime3 -= 1
            if moveTime3 <= 0:
                moveTime3 = 0
                enemy3.move()
                
                if enemy3.x % 20 == 0 and enemy3.y % 20 == 0:
                    if enemy3.col in (enemy2.col, enemy1.col) and enemy3.row in (enemy2.row, enemy1.row):
                        enemy3.speed = 0
                    else:
                        enemy3.speed = enemySpeed
                    if power == True:
                        current = enemy3.y // 20, enemy3.x // 20
                        if not enemy3.exiting:
                            if atIntersection(enemy3.y // 20, enemy3.x // 20) == True:
                                target3, direction, enemy3.lastDirection = nearestIntersection(enemy3)
                                enemy3.direction = direction
                                start = [enemy3.y//20, enemy3.x//20]
                                enemy3.pathNext = 1
                                out = [2,5]
                                if enemy3.x % 20 == 0 and enemy3.y % 20 == 0:
                                    if direction == "U" and enemy3.row-1 >= 0 and not board[enemy3.row-1][enemy3.col] in out: 
                                        start[0] -= 1
                                    if direction == "D" and enemy3.row+1 < len(board)and not board[enemy3.row+1][enemy3.col] in out:
                                        start[0] += 1
                                    if direction == "R" and enemy3.col+1 < len(board[0]) and not board[enemy3.row][enemy3.col+1] in out:
                                        start[1] += 1
                                    if direction == "L" and enemy3.col-1 >= 0 and not board[enemy3.row][enemy3.col-1] in out:
                                        start[1] -= 1
                                current = start
                                enemy3.pathUpdate(target3, current)
                        '''target_row = len(board) - 1 - player.targetRow
                        target_col = len(board[0]) - 1 - player.targetCol
                        target = (target_row, target_col)
                        targetMove(target_row, target_col, targetStatus3, enemy3)'''
                    elif player.fruit == True:
                        targetMove(player.row, player.col, targetStatus3, enemy3)
                        enemy3.pathUpdate(target)
                    else:
                        distanceX = player.col - enemy3.col
                        distanceY = player.row - enemy3.row
                        newTarget = (enemy3.row + (2*distanceY), enemy3.col + (2*distanceX))
                        target_row, target_col = newTarget
                        targetMove(target_row, target_col, targetStatus3, enemy3)
                        enemy3.pathUpdate(target)
                    
            enemy3.collisions(player)
            
        if level > 2:
            enemy4.draw()
            moveTime4 -= 1
            if moveTime4 <=0:
                moveTime4 = 0
                enemy4.move()
                if enemy4.x%20==0 and enemy4.y%20==0:
                    if enemy4.col in (enemy3.col, enemy2.col, enemy1.col) and enemy4.row in (enemy3.row, enemy2.row, enemy1.row):
                        enemy4.speed = 0
                    else:
                        enemy4.speed = enemySpeed
                    if power == True:
                        current = enemy4.y // 20, enemy4.x // 20
                        if not enemy4.exiting:
                            if atIntersection(enemy4.y // 20, enemy4.x // 20) == True:
                                target4, direction, enemy4.lastDirection = nearestIntersection(enemy4)
                                enemy4.direction = direction
                                start = [enemy4.y//20, enemy4.x//20]
                                enemy4.pathNext = 1
                                out = [2,5]
                                if enemy4.x % 20 == 0 and enemy4.y % 20 == 0:
                                    if direction == "U" and enemy4.row-1 >= 0 and not board[enemy4.row-1][enemy4.col] in out: 
                                        start[0] -= 1
                                    if direction == "D" and enemy4.row+1 < len(board) and not board[enemy4.row+1][enemy4.col] in out:
                                        start[0] += 1
                                    if direction == "R" and enemy4.col+1 < len(board[0]) and not board[enemy4.row][enemy4.col+1] in out:
                                        start[1] += 1
                                    if direction == "L" and enemy4.col-1 >= 0 and not board[enemy4.row][enemy4.col-1] in out:
                                        start[1] -= 1
                                current = start
                                enemy4.pathUpdate(target4, current)
                        '''target_row = len(board) - 1 - player.targetRow
                        target_col = len(board[0]) - 1 - player.targetCol
                        target = (target_row, target_col)
                        targetMove(target_row, target_col, targetStatus4, enemy4)'''
                    else:
                        enemy4.targets = []
                        for row in range(len(board)):
                            for column in range(len(board[row])):
                                status4 = outBoundsCheck(row, column)
                                if (board[row][column] == 0 or board[row][column] == 1) and status4 == False: # for all empty spaces or pellets, if fruit not inaccessible:
                                    enemy4.targets.append((row, column)) # add to list of possible positions
                    
                        if enemy4.targets:
                            target4 = random.choice(enemy4.targets)
                            if target4 != (enemy4.row, enemy4.col):
                                target = target4
                            
                        else:
                            target = (player.row, player.col)
                        target_row, target_col = target
                        targetMove(target_row, target_col, targetStatus4, enemy4)
                    enemy4.pathUpdate(target)
            enemy4.collisions(player)
            
        enemy1.draw()
        enemy2.draw()
        enemy1.collisions(player)
        enemy2.collisions(player)
        fruit.randomPos()
    clock.tick(FPS)
    pygame.display.update()
    

pygame.quit()
    

