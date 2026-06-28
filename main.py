


import pygame
import sys
import random
import math

pygame.init()

screen_width = 800
screen_height = 400
screen = pygame.display.set_mode((screen_width,screen_height))
game_title = "Emmy Dodges Kitties"
pygame.display.set_caption(game_title)
fps_cap = 60
fps_timer = pygame.time.Clock()
bg_color = pygame.Color(10,10,10,255)

JUMP_FORCE = 360
GRAVITY = 6
FONT_PATH = "./Fonts/SF_Wonder_Comic.ttf"
FONT_SIZE_1 = 28
FONT_SIZE_2 = 14
font_1 = pygame.font.Font(FONT_PATH,FONT_SIZE_1)
font_2 = pygame.font.Font(FONT_PATH,FONT_SIZE_2)
# DINO_PATH = "./Images/dino_.png"
dino_width = 44
dino_height = 48
offset_y = 40
dino_x = 100
dino_y = screen_height - dino_height - offset_y
# player_dino_img = pygame.transform.scale(pygame.image.load(DINO_PATH).convert_alpha(),(dino_width,dino_height))

emmy_anim_image_list = [pygame.transform.scale(pygame.image.load(f"./Images/emmy_walk_{num}.png").convert_alpha(),(dino_width,dino_height)) for num in range(8)]

GROUND_PATH = "./Images/ground.png"
ground_tile_img = pygame.image.load(GROUND_PATH).convert_alpha()
ground_speed = 150
ground_image_width = ground_tile_img.get_width()
ground_image_height = ground_tile_img.get_height()
ground_tile_1_x = 0
ground_tile_1_y = screen_height - 100
ground_tile_2_x = ground_tile_1_x + ground_image_width
ground_tile_2_y = ground_tile_1_y

ground_rect_height = screen_height - ground_tile_1_y
ground_bottom_rect_1 = pygame.Rect(ground_tile_1_x,ground_tile_1_y,screen_width,ground_rect_height)
sky_rect = pygame.Rect(ground_tile_1_x,0,screen_width,screen_height - ground_rect_height)


# SMALL_CACTUS_PATH = "./Images/cacti-small.png"
# BIG_CACTUS_PATH = "./Images/cacti-big.png"
SMALL_CACTUS_PATH = "./Images/SleepingCat1.png"
BIG_CACTUS_PATH = "./Images/SleepingCat2.png"
cactus_image_list = [pygame.transform.scale(pygame.image.load(SMALL_CACTUS_PATH).convert_alpha(),(30,44)),
                                            pygame.transform.scale(pygame.image.load(BIG_CACTUS_PATH).convert_alpha(),(40,44))]


ptera_image_list = [pygame.transform.scale(pygame.image.load(f"./Images/FlyingCat{img_num+1}.png").convert_alpha(),(46,40)) for img_num in range(2)]


# start_screen_img = pygame.surface.Surface((screen_width/2,screen_height/2))
# start_screen_img.fill("black")

start_screen_img = pygame.image.load("./Images/start_screen_emmy_walker.png").convert()

# game_over_screen_img = pygame.surface.Surface((screen_width/2,screen_height/2))
# game_over_screen_img.fill("black")
game_over_screen_img = pygame.image.load("./Images/game_over_screen_emmy_walker.png").convert()

# game_win_screen_img = pygame.surface.Surface((screen_width/2,screen_height/2))
# game_win_screen_img.fill("black")

game_win_screen_img = pygame.image.load("./Images/game_win_screen_emmy_walker.png").convert()

class GroundTile:
    def __init__(self,image,pos,vel):
        self.image = image
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.rect = self.image.get_rect(topleft = self.pos)

        self.draw_surface = pygame.display.get_surface()


    def update(self,delta_time):
        self.pos += self.vel * delta_time

        self.rect.x = self.pos.x
        self.rect.y = self.pos.y


    def draw(self):
        self.draw_surface.blit(self.image,self.rect)



class FlyersObstacle:
    def __init__(self,image,pos,speed):
        self.image = image
        self.pos = pygame.Vector2(pos)
        self.dir = pygame.Vector2((-1,0))
        self.speed = speed
        self.rect = self.image.get_rect(topleft = self.pos)
        self.active = True
        self.draw_surface = pygame.display.get_surface()

    def update(self,delta_time):
        self.pos += self.dir * self.speed * delta_time

        self.pos.y += math.sin(math.radians(int(self.pos.x)%360))

        if self.pos.x + self.image.get_width() < 0:
            self.active = False

        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

    def draw(self):
        self.draw_surface.blit(self.image,self.rect)


    


class CactusObstacle:
    def __init__(self,image,pos,speed):
        self.image = image
        self.pos = pygame.Vector2(pos)
        self.dir = pygame.Vector2((-1,0))
        self.speed = speed
        self.rect = self.image.get_rect(topleft = self.pos)
        self.draw_surface = pygame.display.get_surface()
        self.active = True


    def update(self,delta_time):
        self.pos += self.dir * self.speed * delta_time

        if self.pos.x + self.image.get_width() < 0:
            self.active = False



        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

    def draw(self):
        self.draw_surface.blit(self.image,self.rect)

class PlayerDino:
    def __init__(self,anim_image_list,pos):
        self.anim_index = 0
        self.anim_speed = 12
        self.anim_image_list = anim_image_list
        self.image = self.anim_image_list[self.anim_index]
        self.pos = pygame.Vector2(pos)
        self.rect = self.image.get_rect(topleft = self.pos)
        self.collision_rect = self.rect.copy()
        self.collision_rect = pygame.Rect.inflate(self.collision_rect,-20,-20)
        self.draw_surface = pygame.display.get_surface()
        self.is_jumping = False
        self.velocity = pygame.Vector2()

    def jump(self,jump_force,delta_time):
        self.velocity.y = -jump_force * delta_time

    def update(self,delta_time,gravity):

        if not self.is_jumping:
            self.anim_index += self.anim_speed * delta_time
            self.image = self.anim_image_list[int(self.anim_index)%len(self.anim_image_list)]
        else:
            self.image = self.anim_image_list[3]



        self.velocity.y += gravity * delta_time
        self.pos += self.velocity

        # keys = pygame.key.get_pressed()
        # if keys[pygame.K_SPACE]:
        #     self.jump(jump_force)
        #     self.is_jumping = True


        if self.pos.y >= dino_y:
            self.pos.y = dino_y
            self.velocity.y = 0.0
            self.is_jumping = False


        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

        self.collision_rect.center = self.rect.center
        # print(self.velocity)

    def draw(self):
        self.draw_surface.blit(self.image,self.rect)
        # pygame.draw.rect(self.draw_surface,"red",self.collision_rect,2)


player_dino = PlayerDino(emmy_anim_image_list,(dino_x,dino_y))

ground_tile_1 = GroundTile(ground_tile_img,(ground_tile_1_x,ground_tile_1_y),(-ground_speed,0))
ground_tile_2 = GroundTile(ground_tile_img,(ground_tile_2_x,ground_tile_2_y),(-ground_speed,0))
ground_tile_list = [ground_tile_1,ground_tile_2]


def reset_game(game_over,cactus_object_list,flyer_object_list,flyer_spawn_time):
    print("reset game")
    cactus_object_list.clear()
    flyer_object_list.clear()

    cactus_object_list = [CactusObstacle(cactus_image_list[0],(800,dino_y),ground_speed),
                          CactusObstacle(cactus_image_list[1],(1200,dino_y),ground_speed)]
    
    player_dino.velocity.y = 0
    player_dino.is_jumping = False
    player_dino.pos.x = dino_x
    player_dino.pos.y = dino_y
    ground_tile_list[0].pos = pygame.Vector2(ground_tile_1_x,ground_tile_1_y)
    ground_tile_list[1].pos = pygame.Vector2(ground_tile_2_x,ground_tile_2_y)

    game_over = False
    flyer_spawn_time = pygame.time.get_ticks()
    return game_over,cactus_object_list,flyer_object_list,flyer_spawn_time



def draw_text(text_string,pos,color,font,anchor_point_str):
    # anchor_point_pos = f"{anchor_point_str} = {pos}"
    text_surf = font.render(text_string,True,color)
    text_rect = text_surf.get_rect()
    exec(f"text_rect.{anchor_point_str} = {pos}")
    pygame.display.get_surface().blit(text_surf,text_rect)


def sub_screen(sub_screen_img,img_pos,anchor_point_str):
    start_screen_rect = start_screen_img.get_rect()
    exec(f"start_screen_rect.{anchor_point_str} = {img_pos}")
    pygame.display.get_surface().blit(sub_screen_img,start_screen_rect)

def main():

    cactus_object_list = [CactusObstacle(cactus_image_list[0],(800,dino_y),ground_speed),
                          CactusObstacle(cactus_image_list[1],(1200,dino_y),ground_speed)
                          ]


    flyer_object_list = []

    flyer_spawn_time = pygame.time.get_ticks()
    flyer_spawn_interval = 3000

    start = False
    game_over = False
    game_win = False
    winning_score = 10
    obstacles_avoided = 0

    run = True
    while run:
        delta_time = fps_timer.tick(fps_cap) / 1000
        screen.fill(bg_color)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    run = False
                
                if event.key == pygame.K_SPACE and not player_dino.is_jumping and not game_over:
                    player_dino.jump(JUMP_FORCE,delta_time)
                    player_dino.is_jumping = True

                if event.key == pygame.K_SPACE and game_over:
                    game_over,cactus_object_list,flyer_object_list,flyer_spawn_time = reset_game(game_over,
                                                                                cactus_object_list,
                                                                                flyer_object_list,
                                                                                flyer_spawn_time)
                    obstacles_avoided = 0
                    start = False

                if event.key == pygame.K_RETURN and not start:
                    start = True

                if event.key == pygame.K_SPACE and game_win:
                    game_over,cactus_object_list,flyer_object_list,flyer_spawn_time = reset_game(game_over,
                                                                                cactus_object_list,
                                                                                flyer_object_list,
                                                                                flyer_spawn_time)
                    game_win = False
                    start = False
                    obstacles_avoided = 0


                

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_SPACE and player_dino.is_jumping:
                    player_dino.velocity.y /= 4
        pygame.draw.rect(screen,pygame.Color(222,40,255,255),sky_rect)      
        pygame.draw.rect(screen,pygame.Color(255,97,76,255),ground_bottom_rect_1)

        if not game_over and start and not game_win:
            if obstacles_avoided >= winning_score:
                game_win = True
                

            if pygame.time.get_ticks() >= flyer_spawn_time + flyer_spawn_interval:
                rand_altitude = 100 + random.randint(0,100)
                flyer_object_list.append(FlyersObstacle(random.choice(ptera_image_list),(screen_width,rand_altitude),ground_speed))
                flyer_spawn_time = pygame.time.get_ticks()

            for ground_tile in ground_tile_list:
                ground_tile.update(delta_time)
                # ground_tile.draw()

            if ground_tile_list[0].pos.x + ground_image_width <= 0:
                ground_tile_list[0].pos.x = ground_tile_list[1].pos.x + ground_image_width
            
            if ground_tile_list[1].pos.x + ground_image_width <= 0:
                ground_tile_list[1].pos.x = ground_tile_list[0].pos.x + ground_image_width


            for cactus in cactus_object_list:
                cactus.update(delta_time)

                if cactus.rect.colliderect(player_dino.collision_rect):
                    game_over = True

                if not cactus.active:
                    cactus.image = random.choice(cactus_image_list)
                    rand_x = screen_width + 400 + random.randint(0,300)
                    cactus.pos = pygame.Vector2(rand_x,dino_y)
                    obstacles_avoided += 1
                    cactus.active = True

                # cactus.draw()


            for flyer in flyer_object_list:
                flyer.update(delta_time)

                if flyer.rect.colliderect(player_dino.collision_rect):
                    game_over = True

                if not flyer.active:
                    obstacles_avoided += 1
                    flyer_object_list.remove(flyer)

                # flyer.draw()

            player_dino.update(delta_time,GRAVITY)



        for ground_tile in ground_tile_list:
            ground_tile.draw()

        for flyer in flyer_object_list:
            flyer.draw()

        for cactus in cactus_object_list:
            cactus.draw()

       
        player_dino.draw()

        draw_text(f"Obstacles avoided: {obstacles_avoided}",(screen_width*0.05,screen_height*0.05),"white",font_2,"topleft")

        if not start:
            draw_text("Hit the Enter Key to start!",(screen_width*0.5,screen_height*0.2),"white",font_1,"center")
            sub_screen(start_screen_img,(screen_width/2,screen_height/2),"center")

        if game_over:
            draw_text("Game Over!",(screen_width*0.5,screen_height*0.1),"white",font_1,"center")
            draw_text("Hit the Space Bar to retry!",(screen_width*0.5,screen_height*0.2),"white",font_2,"center")
            sub_screen(game_over_screen_img,(screen_width/2,screen_height/2),"center")

        if game_win:
            draw_text("You Won!",(screen_width*0.5,screen_height*0.1),"white",font_1,"center")
            draw_text("Hit the Space Bar to retry!",(screen_width*0.5,screen_height*0.2),"white",font_2,"center")
            sub_screen(game_win_screen_img,(screen_width/2,screen_height/2),"center")

        # print(len(flyer_object_list))

        pygame.display.update()
    flyer_object_list.clear()


if __name__ == "__main__":
    main()




    cactus_image_list.clear()
    ptera_image_list.clear()
    pygame.quit()
    sys.exit()
    quit()