import pygame, sys, time, math
pygame.init()
W,H = 900,420
screen = pygame.display.set_mode((W,H))
pygame.display.set_caption("Hardware Circuit Simulator - Arduino-style")
font = pygame.font.SysFont("Arial", 16)
clock = pygame.time.Clock()

def draw_box(x,y,w,h,label):
    pygame.draw.rect(screen, (30,34,40), (x,y,w,h), border_radius=8)
    t = font.render(label, True, (220,220,220)); screen.blit(t, (x+8,y+8))

def draw_flow(a,b,phase):
    pygame.draw.line(screen, (80,160,220), a, b, 3)
    for i in range(6):
        p = (phase + i*0.12) % 1.0
        x = a[0] + (b[0]-a[0])*p; y = a[1] + (b[1]-a[1])*p
        pygame.draw.circle(screen, (240,200,80), (int(x),int(y)), 5)

phase = 0.0
while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
    screen.fill((12,14,20))
    # components
    draw_box(40,60,180,100,"PPG (HR/SpO2)")
    draw_box(40,200,180,100,"GSR Sensor")
    draw_box(260,120,200,160,"Arduino Nano (MCU)")
    draw_box(500,80,200,100,"Battery & PMIC")
    draw_box(740,120,120,120,"BLE Module")
    draw_box(740,260,120,80,"OLED")
    # flows
    draw_flow((130,110),(360,180),phase)
    draw_flow((130,250),(360,180),phase+0.2)
    draw_flow((460,170),(740,180),phase+0.4)
    draw_flow((460,170),(740,290),phase+0.6)
    screen.blit(font.render("Animated data: Sensors -> MCU -> BLE/OLED (conceptual)", True, (180,180,180)), (40,20))
    pygame.display.flip()
    phase = (phase + 0.008) % 1.0
    clock.tick(30)