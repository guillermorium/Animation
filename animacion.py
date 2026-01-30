# -*- coding: utf-8 -*-
"""
Created on Mon Apr  7 09:46:58 2025

@author: guille
"""

# =============================================================================
# LIBRERIES
# =============================================================================

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.path import Path

# =============================================================================
# FUNCTIONS
# =============================================================================

# Define the box where the ball is bouncing
def polygon(n_lados, polar=True):
    angles = np.linspace(0, 2*np.pi, n_lados, endpoint=False)
    V_x, V_y = np.cos(angles), np.sin(angles)
    V_x = np.hstack((V_x, V_x[0]))
    V_y = np.hstack((V_y, V_y[0]))
    
    if polar==False:
        return V_x, V_y
    
    r = np.sqrt(V_x**2 + V_y**2)
    theta = np.arctan2(V_y,V_x) # 2 for radians
    
    return theta, r

# Init animation function
def init():
    ln.set_data([],[])
    ball.set_data([],[])
    return ln, ball,

# Frame animation updating
def update(frame):
    global x_anim, y_anim, vx_anim, vy_anim # to catch the initial situation
    
    # box frame update
    theta_anim = theta + np.pi/180*frame
    ln.set_data(theta_anim, r)
    
    # bouncing ball frame update
    g = 1       # gravity
    dt = 0.04   # time step for the dynamic evolution
    loss = 0.8  # kept energy after a bounce (it's a percentage %)
    
    # updated vertices to check if the ball is outside the polygon
    Vx, Vy = r*np.cos(theta_anim), r*np.sin(theta_anim)
    vertices = np.array([Vx,Vy]).transpose() # right format for Path
    box = Path(vertices)
    
    # if it is inside the box, continues the movement checking the gravity
    if box.contains_point((x_anim+vx_anim*dt, y_anim+vy_anim*dt)):
        vx_anim, vy_anim = vx_anim, vy_anim - g*dt
        x_anim, y_anim = x_anim + vx_anim*dt , y_anim + vy_anim*dt      
        
    # if it goes out the box, the ball bounces
    else:
        # first, we calculate in which edge is bouncing the ball
        dist = [np.linalg.norm(vertices[i] - [x_anim,y_anim]) for i in range(len(vertices)-1)]
        closed2 = np.argsort(dist)[:2] # 1 is the closest vertex
        
        # second, we see the normal direction of that edge
        edge = vertices[closed2[0]] - vertices[closed2[1]]
        ortog_dir = -edge[1], edge[0]
        bounce_angle = np.arctan2(ortog_dir[0], ortog_dir[1])%(2*np.pi) # deviation of the vertical
            
        # third, continues the movement checking the physics of the collision
        vx_anim, vy_anim = loss*( vx_anim*np.cos(2*bounce_angle)-vy_anim*np.sin(2*bounce_angle) ), loss*( -vx_anim*np.sin(2*bounce_angle)-vy_anim*np.cos(2*bounce_angle) )
        x_anim, y_anim = x_anim + vx_anim*dt, y_anim + vy_anim*dt    
        print(bounce_angle*180/np.pi)
    # recover the polar coordinates and plot the frame
    theta_ball_anim = np.arctan2(y_anim, x_anim)
    r_ball_anim = np.sqrt(x_anim**2 + y_anim**2)
    ball.set_data(theta_ball_anim, r_ball_anim)
    return ln, ball,


# plot configuration
fig = plt.figure()
ax = fig.add_subplot(111,polar=True)
ax.grid(False)
ax.set_yticklabels([])

# initial values
N = 6                           # number of edges
theta, r = polygon(N)           # vertices of the box
x = np.array([0.5])     # ball initial coordinates
y = np.array([0.0]) 
vx0, vy0 = np.array([0.0, 2.0]) # ball initial velocity

# starting the animation
ln, = plt.plot(theta, r, color='black', animated=True)
ball, = plt.plot(x, y, 'or', animated=True)
x_anim, y_anim = x, y
vx_anim, vy_anim = vx0, vy0

# Creating the animation
ani = FuncAnimation(fig, update, frames=int(360/N),
                    init_func=init, blit=True, repeat=True, interval=50)

plt.show()