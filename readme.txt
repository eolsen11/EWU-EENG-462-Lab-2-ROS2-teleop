I ran into issues with the USB to serial adapter on the yaboom board. It was not showing up as a serial device.
Running LSUSB made the board show up, but it did not show up as a serial device in /dev (It also didn't show up
using dmesg)

I found the driver for the CH340 usb to serial converter is in the Linux kernel, but it wasn't built into the
Jetson board's kernel
https://github.com/torvalds/linux/commits/master/drivers/usb/serial/ch341.c

There's this suspect repo I found that purports to have the kernel modules in it
https://github.com/DecaturMakers/CH340_drivers-Linux-Mac-Windows
It wouldn't build properly due to changes in linux's libs since kernel version 2 (we're on 6 rn)

I found another repo from the manufacturer of the chip
https://github.com/WCHSoftGroup/ch341ser_linux
It built successfully and I was able to load the driver as a kernel module
I'll need to figure out how to load it automatically at system boot
The device showed up as /dev/ttyCH341USB0

I followed this tutorial to install yahboom's drivers for ROS in python, installing them globally and not
to the particular workspace. This is since no future labs will require a different robot
https://my.cytron.io/tutorial/startup-guide-to-yahboom-ros-robot-control-board
The udev rules didn't work properly, so I might have to write my own later on, or add my user to the dialout group

Sure enough, following https://github.com/Roblibs/Rosmaster_Lib within a python shell gave me permission errors
running
sudo usermod -a -G dialout rob1
then logging back in and out again worked to fix this

I was able to make the motors turn with this code
>>> from Rosmaster_Lib import Rosmaster
>>> rm = Rosmaster(com="/dev/ttyCH341USB0", debug=True)
cmd_delay=0.002s
Rosmaster Serial Opened! Baudrate=115200
uartServo_torque: [255, 252, 4, 34, 1, 39]
>>> rm.create_receive_threading()
----------------create receive threading--------------
>>> rm.set_beep(100)
beep: [255, 252, 5, 2, 100, 0, 107]
>>> rm.set_beep(500000)
---set_beep error!---
>>> rm.set_beep(5000)
beep: [255, 252, 5, 2, 136, 19, 162]
>>> rm.set_motor(5, 5, 5, 5)
motor: [255, 252, 7, 16, 5, 5, 5, 5, 43]
>>> rm.set_motor(0, 0, 0, 0)
motor: [255, 252, 7, 16, 0, 0, 0, 0, 23]

There doesn't seem to exist any documentation for the board outside of the tutorials, so here's the ros2 driver
source code
https://github.com/Roblibs/Rosmaster_Lib/blob/main/Rosmaster_Lib/Rosmaster_Lib.py

To get the USB serial adapter kernel driver to load at boot
I copied ch341.ko to /lib/modules/(kernel)/drivers then appended the text ch341 in the file /etc/modules
As described here
https://stackoverflow.com/questions/4356224/how-to-load-a-custom-module-at-the-boot-time-in-ubuntu
I do not like this as it won't survive kernel updates. I'll need to rebould and move this again if I ever update
the kernel

Now that the system is out of the way I can now build up the ROS2 workspace
I need to have two nodes, one for the teleop controller and one to control the motors
They are connected via a topic. The teleop controller publishes and the motor driver controlls the motors
Ideally I'd use the urdf from
https://github.com/deborggraever/ros2-mecanum-bot/blob/main/mecanumbot_description/urdf/mecanumbot.urdf
and
https://github.com/ros2/teleop_twist_keyboard

teleop_twist_keyboard publishes to a topic called /cmd_vel of type geometry_msgs/msg/Twist

General node structure taken from
https://codewithurooj.github.io/my_book/docs/chapter-2-ros2/python-nodes

For future reference I can get a battery voltage level with the command rm.get_battery_voltage()

I wrote a simple subscriber that just echoed the incoming twists. I needed to name the topic
cmd_vel, same as the teleop_twist_keyboard was publishing to

I couldn't quite get a launch file to work. I'll look into doing it for later labs.

Looked at this link to get a general idea of how to parse twists for our robot
https://docs.hello-robot.com/0.3/ros2/twist_control/
I learned that we don't need msg.angular.x or msg.angular.y since we're only able to rotate around the
z axis.

# I used this link to find the equations to link motor speed to the desired velocity from the twist
https://docs.hiwonder.com/projects/TurboPi/en/advanced/docs/3.mecanum_wheel_control.html


I put a piece of paper on the wheel to find the motor's peak RPM at a value of 100

From putting a flag on the wheel and measuring RPM, I got about 3 RPM for a value of 100, and 1.5 RPM for a value of 50. so that means to convert RPM to our desired value, we multiply by (100/3)

Our wheel radius is 4cm so that means we have a relationship of velcoity in m/s to RPM of 1250/3pi


