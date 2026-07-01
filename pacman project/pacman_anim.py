import pygame
import math

pygame.init()

screen = pygame.display.set_mode((1000,700))

pygame.display.set_caption("animation test")

white = (255,255,255)

class spritesheet(object):
    def __init__(self, filename):
        try:
            self.sheet = pygame.image.load(filename).convert_alpha()
        except (pygame.error, message):
            print("Unable to load spritesheet image:"), filename
            raise (SystemExit, message)
    # Load a specific image from a specific rectangle
    def image_at(self, rectangle, colorkey = None):
        "Loads image from x,y,x+offset,y+offset"
        rect = pygame.Rect(rectangle)
        image = pygame.Surface(rect.size).convert_alpha()
        image.set_alpha(255)
        image.fill(0)
        image.blit(self.sheet, (0, 0), rect)
        if colorkey is not None:
            if colorkey == -1:
                colorkey = image.get_at((0,0))
            image.set_colorkey(colorkey, pygame.RLEACCEL)
        return image
    # Load a whole bunch of images and return them as a list
    def images_at(self, rects, colorkey = None):
        "Loads multiple images, supply a list of coordinates" 
        return [self.image_at(rect, colorkey) for rect in rects]
    # Load a whole strip of images
    def load_strip(self, rect, image_count, colorkey = None):
        "Loads a strip of images and returns them as a list"
        tups = [(rect[0]+rect[2]*x, rect[1], rect[2], rect[3])
                for x in range(image_count)]
        return self.images_at(tups, colorkey)

def animationRun():
    ss = spritesheet('pacman_sheet.png')
    # Sprite is 64x70 pixels at location 0,0 in the file
    image = ss.image_at((0, 0, 64, 70))
    images = []
    # Load four images into an array, their transparent bit is (255, 255, 255)
    images = ss.images_at([(0, 0, 64, 70),(64, 0, 64,70),(128, 0, 64, 70),(192, 0, 64, 70)])
    frame = 0
    timer = 60

    run = True
    while run:
        for event in pygame.event.get():
            
            if event.type == pygame.QUIT:
                run = False

        screen.fill(white)
        
        timer -= 1
        if timer == 0:
            frame += 1
            timer = 60
            if frame >= 4:
                frame = 0
        screen.blit(images[frame], (0,0))

        pygame.display.update()

    pygame.quit()

if __name__ == "__main__":
    animationRun()
