import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/rob1/eeng_462/lab2/lab2/install/mecanum_robot'
