# EDA Playground Automation

This open source program provides a seemingly remote interraction with edaplayground.com for thoese who don't want to open it manually through a browser everytime.

## DEMO


https://github.com/user-attachments/assets/cc742c26-a605-464e-9f97-45ac29b374d5


---
## Requirements

Chrome version 70 or later

## Setup

Before you run, make sure that:
-   No other chrome session is open,
-   Refer to the config.json to change the varibles based on your needs.


## Use
   you can edit testbench.sv, design.sv, and hexfile.dat for memory if necessary 

1. Install python and pip if not installed

2. Create a virtual environment:
   ```sh
   python3 -m venv venv
   source venv/bin/activate

3. Install requirements
   ```sh
   pip install -r requirements.txt

4. Change the variables within the main function in main.py based on your system and needs

5. Run main.py
   ```sh
   python3 -u main.py
