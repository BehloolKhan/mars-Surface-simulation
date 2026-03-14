#import the libraries we need:
#
import pygame # for rendering
import random # for generating random x co-ordinates
from queue  import Queue # for our discovered set
import numpy as np
import math

#setting the constants for this simulation

#colors
BedRockColor = (80, 75, 70)
DuriCrustColor = (185, 120, 170)
SandDunesColor = (225, 160, 110)
GravelColor = (120, 90, 70)
LooseDustColor = (210, 100, 50)
BoulderColor = (50, 45, 45)

class nodeType(object):

    def __init__(self, color:tuple[int], cost:float|int, frequency:float):

        self.color = color
        self.cost = cost
        self.frequency = frequency



Tile_SIZE = (4, 4) #width and height of tile



class Node(pygame.sprite.Sprite):

    def __init__(self, parentSurface:pygame.Surface, tileSize:tuple[int], coordinates:tuple[int], typeOfNode:nodeType):
        
        self.surface = pygame.Surface(tileSize)
        self.typeOfNode = typeOfNode
        self.surface.fill(self.typeOfNode.color)
        self.coordinates = coordinates
        self.parent = parentSurface

    def draw(self):
        self.parent.blit(self.surface, self.coordinates) #get the top left co-ordinates





def collision(parent:pygame.Surface, coordinates:tuple[int]) -> bool:

    if outOfRange(coordinates, parent.get_width(), parent.get_height()):

        return True
    
    return parent.get_at(coordinates) != DuriCrustColor

def outOfRange(coordinates, WIDTH, HEIGHT):

    if (coordinates[0] < 0 or coordinates[0] >= WIDTH):
        return True
    elif (coordinates[1] < 0 or coordinates[1] >= HEIGHT):
        return True
    
    return False

#method is used when creating blobs

def getNew(coordinates:tuple[int], move):

    if move == "UP":
        return (coordinates[0], coordinates[1]-4)
    elif move == "DOWN":
        return (coordinates[0], coordinates[1]+4)
    elif move == "LEFT":
        return (coordinates[0]-4, coordinates[1])
    elif move == "RIGHT":
        return (coordinates[0]+4, coordinates[1])
    

    

def drawSandDunes(parentSurface:pygame.Surface) -> set:

    #node type
    SandDuneType = nodeType(SandDunesColor, 20.0, 0.07)

    WIDTH = parentSurface.get_width()
    HEIGHT = parentSurface.get_height()


    count = SandDuneType.frequency*WIDTH*HEIGHT
    count = int(count) // 16

    MOVES = ["UP", "DOWN", "LEFT", "RIGHT"]

    #starting coordinate
    current_x = random.randint(1, WIDTH//4)
    current_x*=4

    current_y = random.randint(1, HEIGHT//4)
    current_y*=4

    current_node = Node(parentSurface, Tile_SIZE, (current_x, current_y), SandDuneType)
    current_node.draw()

    current_coordinates = (current_x, current_y)

    #for now lets see if we can get one nice bed rock
    for i in range(0, count):

        #next get MOVE

        move = MOVES[random.randint(0, 3)]
        newCoordinates = getNew(current_coordinates, move)

        numberOfTries = 0

        

        while collision(parentSurface, newCoordinates) and numberOfTries < 4: #implemented count so we can move on instead of being stuck in an inifnite loop
            move = MOVES[random.randint(0, 3)]
            newCoordinates = getNew(current_coordinates, move)
            numberOfTries+=1

        newNode = Node(parentSurface, Tile_SIZE, newCoordinates, SandDuneType)
        newNode.draw()

        current_coordinates = newCoordinates


def drawBedRock(parentSurface:pygame.Surface, visited:set) -> set:

    frontier = []
    MOVES = ["UP", "DOWN", "LEFT", "RIGHT"]

    BedRockType = nodeType(BedRockColor, 1.0, 0.1)
    count = BedRockType.frequency*parentSurface.get_width()*parentSurface.get_height()
    count = int(count) // (16*4)

    randomX = 4*random.randint(1, parentSurface.get_width()//4)
    randomY = 4*random.randint(1, parentSurface.get_height()//4)

    START_ = (randomX, randomY)
    visited.add(START_)
    frontier.append(START_)

    
    j = 0

    while ( j < count ) and (frontier):

        currentCoordinates = frontier.pop(0)


        for i in range(0, 2):

            center_x = currentCoordinates[0]
            center_y = currentCoordinates[1]

            if MOVES[i] == "UP":
                center_y -= 4
            elif MOVES[i] == "DOWN":
                center_y += 4
            elif MOVES[i] == "LEFT":
                center_x -= 4
            elif MOVES[i] == "RIGHT":
                center_x += 4

            if (center_x, center_y) not in visited:
                #we have not visited this node yet
                visited.add((center_x, center_y))
                frontier.append((center_x, center_y))

                j+=1

        random.shuffle(MOVES)

    return visited

    




    


def drawGravel(parentSurface:pygame.Surface):

    gravelType = nodeType(GravelColor, 2.5, 0.2)
    countTiles = int(gravelType.frequency*parentSurface.get_height()*parentSurface.get_width())
    countTiles = countTiles//16

    for i in range(1, countTiles+1):

        currentX = 4*random.randint(1, parentSurface.get_width()//4 - 1)
        currentY = 4*random.randint(1, parentSurface.get_height()//4 - 1)

        while collision(parentSurface, (currentX, currentY)):
            currentX = 4*random.randint(1, parentSurface.get_width()//4 - 1)
            currentY = 4*random.randint(1, parentSurface.get_height()//4 - 1)

        currentNode = Node(parentSurface, Tile_SIZE, (currentX, currentY), gravelType)
        currentNode.draw()


def drawLooseDust(parentSurface:pygame.Surface) -> None:

    dustType = nodeType(LooseDustColor, 5.0, 0.15)
    total_pixels = parentSurface.get_width() * parentSurface.get_height()
    countTiles = int(dustType.frequency * total_pixels) // 16
    
    placed = 0
    # Controls the "length" of a single smear before picking a new start point
    streak_length = 100

    while placed < countTiles:
        # Pick a random starting point for a new smear
        start_x = random.randint(0, (parentSurface.get_width() // 4)) * 4
        start_y = random.randint(0, (parentSurface.get_height() // 4)) * 4
        
        curr_x, curr_y = start_x, start_y
        
        for i in range(streak_length):
            if placed >= countTiles: #just a double check
                break
                
            if not collision(parentSurface, (curr_x, curr_y)):
                newNode = Node(parentSurface, Tile_SIZE, (curr_x, curr_y), dustType)
                newNode.draw()
                placed += 1
            
            # 80% chance to move horizontally (Left or Right)
            if random.random() < 0.80:
                curr_x += random.choice([-4, 4])
            else:
                # 20% chance to drift vertically
                curr_y += random.choice([-4, 4])


def drawBoulders(parentSurface:pygame.Surface) -> None:

    boulderType = nodeType(BoulderColor, float("inf"), 0.03)
    total_pixels = parentSurface.get_width()*parentSurface.get_height()*0.03
    total_pixels = int(total_pixels) // 16



def dilateAndDraw(parentSurface:pygame.Surface, visited:set, rockType:nodeType):
    
    # --- 1. DILATE: Add every neighbor to fill internal cracks ---
    dilated_set = set(visited)
    for x, y in visited:
        for dx, dy in [(0, 4), (0, -4), (4, 0), (-4, 0)]:
            dilated_set.add((x + dx, y + dy))

    for x, y in dilated_set:
        currentNode = Node(parentSurface, Tile_SIZE, (x, y), rockType)
        currentNode.draw()

    return dilated_set

    

    """
    
    # --- 2. ERODE: Remove tiles that touch an empty space ---
    eroded_set = set()
    for x, y in dilated_set:
        # Check if ALL 4 neighbors are in the dilated set
        neighbors = 0
        for dx, dy in [(0, 4), (0, -4), (4, 0), (-4, 0)]:
            if (x + dx, y + dy) in dilated_set:
                neighbors += 1
        
        # Only keep the tile if it is "surrounded" (internal)
        if neighbors == 4:
            eroded_set.add((x, y))
            
    return eroded_set
    """

def drawBedRocks(parentSurface:pygame.Surface) -> None:

    BedRockType = nodeType(BedRockColor, 1.0, 0.1)

    visited = set()
    
    for i in range (0, 4):
        visited = drawBedRock(parentSurface, visited)
        visited = dilateAndDraw(parentSurface, visited, BedRockType)
    



pygame.init()

#set up the screen

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
screen.fill(DuriCrustColor) # bg color

#set up game loop
running = True

haveWeDrawnAll = False

while running:
    
    #event handler
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

    if not haveWeDrawnAll:
        drawBedRocks(screen)
        drawSandDunes(screen)
        drawGravel(screen)
        drawLooseDust(screen)
        haveWeDrawnAll = True
    
    pygame.display.flip()

#close all pygame windows
pygame.quit()