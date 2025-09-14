import pygame
import math
import sys
import neat
import os
import re
import waarde  # Importing waarde.py to save AI state
from datetime import datetime

# Scherminstellingen
screen_width = 1500
screen_height = 800
generation = 0
MAX_GEN_DURATION = 10000  # Maximum tijd per generatie in milliseconden (10 seconden)

class Car:
    def __init__(self):
        self.surface = pygame.image.load("Assets/car.png")
        self.surface = pygame.transform.scale(self.surface, (100, 100))
        self.rotate_surface = self.surface
        self.pos = [700, 650]
        self.angle = 0
        self.speed = 0
        self.max_speed = 20
        self.min_speed = 1
        self.center = [self.pos[0] + 50, self.pos[1] + 50]
        self.radars = []
        self.radars_for_draw = []
        self.is_alive = True
        self.goal = False
        self.distance = 0
        self.time_spent = 0
        self.gas_pressed = False
        self.brake_pressed = False
        self.checkpoint_bonus = 0  # To track how many checkpoints the car has passed

    def draw(self, screen):
        screen.blit(self.rotate_surface, self.pos)
        self.draw_radar(screen)

    def draw_radar(self, screen):
        for r in self.radars:
            pos, dist = r
            pygame.draw.line(screen, (0, 255, 0), self.center, pos, 1)
            pygame.draw.circle(screen, (0, 255, 0), pos, 5)

    def check_collision(self, map):
        self.is_alive = True
        for p in self.four_points:
            if map.get_at((int(p[0]), int(p[1]))) == (255, 255, 255, 255):
                self.is_alive = False
                break

    def check_radar(self, degree, map):
        length = 0
        x = int(self.center[0] + math.cos(math.radians(360 - (self.angle + degree))) * length)
        y = int(self.center[1] + math.sin(math.radians(360 - (self.angle + degree))) * length)

        while not map.get_at((x, y)) == (255, 255, 255, 255) and length < 300:
            length += 1
            x = int(self.center[0] + math.cos(math.radians(360 - (self.angle + degree))) * length)
            y = int(self.center[1] + math.sin(math.radians(360 - (self.angle + degree))) * length)

        dist = int(math.sqrt(math.pow(x - self.center[0], 2) + math.pow(y - self.center[1], 2)))
        self.radars.append([(x, y), dist])

    def update(self, map):
        # Update speed based on gas or brake
        if self.gas_pressed:
            self.speed += 1
            if self.speed > self.max_speed:
                self.speed = self.max_speed
        if self.brake_pressed:
            self.speed -= 1
            if self.speed < self.min_speed:
                self.speed = self.min_speed

        # Update position based on angle and speed
        self.rotate_surface = self.rot_center(self.surface, self.angle)
        self.pos[0] += math.cos(math.radians(360 - self.angle)) * self.speed
        self.pos[1] += math.sin(math.radians(360 - self.angle)) * self.speed
        self.distance += self.speed
        self.time_spent += 1

        # Boundary checks
        if self.pos[0] < 20:
            self.pos[0] = 20
        elif self.pos[0] > screen_width - 120:
            self.pos[0] = screen_width - 120

        if self.pos[1] < 20:
            self.pos[1] = 20
        elif self.pos[1] > screen_height - 120:
            self.pos[1] = screen_height - 120

        # Calculate 4 collision points
        self.center = [int(self.pos[0]) + 50, int(self.pos[1]) + 50]
        length = 40
        left_top = [self.center[0] + math.cos(math.radians(360 - (self.angle + 30))) * length,
                    self.center[1] + math.sin(math.radians(360 - (self.angle + 30))) * length]
        right_top = [self.center[0] + math.cos(math.radians(360 - (self.angle + 150))) * length,
                     self.center[1] + math.sin(math.radians(360 - (self.angle + 150))) * length]
        left_bottom = [self.center[0] + math.cos(math.radians(360 - (self.angle + 210))) * length,
                       self.center[1] + math.sin(math.radians(360 - (self.angle + 210))) * length]
        right_bottom = [self.center[0] + math.cos(math.radians(360 - (self.angle + 330))) * length,
                        self.center[1] + math.sin(math.radians(360 - (self.angle + 330))) * length]
        self.four_points = [left_top, right_top, left_bottom, right_bottom]

        self.check_collision(map)
        self.radars.clear()
        for d in range(-90, 120, 45):
            self.check_radar(d, map)

        # Check for checkpoints and give bonus points
        self.check_checkpoint(map)

    def check_checkpoint(self, map):
        """ Check if the car is in a checkpoint (green pixels) """
        car_center_x, car_center_y = int(self.center[0]), int(self.center[1])
        color = map.get_at((car_center_x, car_center_y))

        # Check if the color is green (checkpoint)
        if color == (0, 255, 0, 255):  # RGB (0, 255, 0) for green
            self.checkpoint_bonus += 1000  # Add bonus points
            return True
        return False

    def get_data(self):
        radars = self.radars
        ret = [0, 0, 0, 0, 0]
        for i, r in enumerate(radars):
            ret[i] = int(r[1] / 30)
        return ret

    def get_alive(self):
        return self.is_alive

    def get_reward(self):
        """ Modify the reward function to include checkpoint bonus """
        return (self.distance / 50.0) + (self.speed * 2) + self.checkpoint_bonus

    def rot_center(self, image, angle):
        orig_rect = image.get_rect()
        rot_image = pygame.transform.rotate(image, angle)
        rot_rect = orig_rect.copy()
        rot_rect.center = rot_image.get_rect().center
        rot_image = rot_image.subsurface(rot_rect).copy()
        return rot_image

def run_car(genomes, config):
    nets = []
    cars = []

    for id, g in genomes:
        net = neat.nn.FeedForwardNetwork.create(g, config)
        nets.append(net)
        g.fitness = 0
        cars.append(Car())

    pygame.init()
    screen = pygame.display.set_mode((screen_width, screen_height))
    clock = pygame.time.Clock()
    generation_font = pygame.font.SysFont("Arial", 70)
    font = pygame.font.SysFont("Arial", 30)
    map = pygame.image.load('Assets/map.png')

    global generation
    generation += 1

    # Starttijd van de generatie
    gen_start_time = datetime.now()

    while True:
        # Controleer of de generatie langer duurt dan de toegestane tijd
        if pygame.time.get_ticks() - (gen_start_time - datetime.now()).total_seconds() * 1000 > MAX_GEN_DURATION:
            break  # Verlaat de lus als de tijdslimiet is overschreden

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit(0)

        for index, car in enumerate(cars):
            output = nets[index].activate(car.get_data())
            steer = output[0]
            gas = output[1]
            brake = output[2]

            # Stel stuurhoek in
            if steer > 0.5:
                car.angle += 10
            else:
                car.angle -= 10

            # Stel gas of rem in
            car.gas_pressed = gas > 0.5
            car.brake_pressed = brake > 0.5

        # Update the car and fitness
        remain_cars = 0
        for i, car in enumerate(cars):
            if car.get_alive():
                remain_cars += 1
                car.update(map)
                genomes[i][1].fitness += car.get_reward()

        if remain_cars == 0:
            break

        screen.blit(map, (0, 0))
        for car in cars:
            if car.get_alive():
                car.draw(screen)

        text = generation_font.render("Generation : " + str(generation), True, (255, 255, 0))
        text_rect = text.get_rect()
        text_rect.center = (screen_width / 2, 100)
        screen.blit(text, text_rect)
        pygame.display.update()
        clock.tick(60)

    # After the simulation, save the relevant data to MySQL
    for car in cars:
        if not car.get_alive():
            continue
        score = car.get_reward()
        ronde = generation  # Assuming each generation is a round
        starttijd =  gen_start_time.strftime("%H:%M:%S") # Replace with actual start time logic
        eindtijd = datetime.now().strftime("%H:%M:%S")  # Replace with actual end time logic
        game_settings = "Default settings"  # Replace with actual game settings
        user_ID = 1  # Replace with actual user ID logic
        datum = datetime.now().strftime("%Y-%m-%d")
        
        # Save to MySQL
        waarde.save_ai_state(game_settings, user_ID, starttijd, eindtijd, score, user_ID, ronde, datum)
        break  # Save only for the first car that is alive

def find_latest_checkpoint():
    checkpoint_files = [f for f in os.listdir('.') if re.match(r'neat-checkpoint-\d+', f)]
    if not checkpoint_files:
        return None
    
    checkpoints = [int(re.search(r'\d+', f).group()) for f in checkpoint_files]
    latest_checkpoint_number = max(checkpoints)
    return f'neat-checkpoint-{latest_checkpoint_number}'

def run(config_file):
    checkpoint_file = find_latest_checkpoint()
    
    if checkpoint_file:
        print("Loading from checkpoint:", checkpoint_file)
        p = neat.Checkpointer.restore_checkpoint(checkpoint_file)
    else:
        print("Starting new population...")
        config = neat.config.Config(neat.DefaultGenome, neat.DefaultReproduction,
                                    neat.DefaultSpeciesSet, neat.DefaultStagnation, config_file)
        p = neat.Population(config)

    p.add_reporter(neat.StdOutReporter(True))
    p.add_reporter(neat.StatisticsReporter())
    p.add_reporter(neat.Checkpointer(5))

    p.run(run_car, 50)

if __name__ == "__main__":
    config_file = "config-feedforward.txt"
    run(config_file)