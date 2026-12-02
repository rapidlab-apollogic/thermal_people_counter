<p float="left">
  <a href="https://rapidlab.io/" target="_blank"><img src="https://rapidlab.io/wp-content/uploads/2023/12/logo_rapidlab.svg" width="160" alt="Rapidlab logo"></a>
  
  <a href="https://www.ultralytics.com/" target="_blank"><img src="https://raw.githubusercontent.com/ultralytics/assets/main/logo/Ultralytics_Logotype_Original.svg" width="130" alt="Ultralytics logo"></a>
</p>

# 🛠 Thermal People Counter

A project created to monitor people passing trough a specific entryway or door. It is designed to be used with a thermal camera 
mounted on the top of an entrance and in this particular project, Lepton Thermal Camera has been used.

The detector itself is an [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) model fine-tuned on a custom dataset. 
If you wish to get the full access to the dataset, please, [contact us](https://rapidlab.io/contact-us/).

People detection is followed by a tracking model originally implemented by Alex Bewley in his repository [Sort](https://github.com/abewley/sort).

The Thermal People Counter project has been successfully transferred and launched on a [Jeston Nano Module](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-nano/product-development/) based edge device.

[![Template CI](https://github.com/ultralytics/template/actions/workflows/ci.yml/badge.svg)](https://github.com/ultralytics/template/actions/workflows/ci.yml) [![Ultralytics Actions](https://github.com/ultralytics/template/actions/workflows/format.yml/badge.svg)](https://github.com/ultralytics/template/actions/workflows/format.yml) <a href="https://discord.com/invite/ultralytics"><img alt="Discord" src="https://img.shields.io/discord/1089800235347353640?logo=discord&logoColor=white&label=Discord&color=blue"></a> <a href="https://community.ultralytics.com/"><img alt="Ultralytics Forums" src="https://img.shields.io/discourse/users?server=https%3A%2F%2Fcommunity.ultralytics.com&logo=discourse&label=Forums&color=blue"></a> <a href="https://reddit.com/r/ultralytics"><img alt="Ultralytics Reddit" src="https://img.shields.io/reddit/subreddit-subscribers/ultralytics?style=flat&logo=reddit&logoColor=white&label=Reddit&color=blue"></a>

## 🇪🇺 Funding

This software is a result of the R&D project *"Universal IoT device for counting people and monitoring body temperature
in public transport and buildings using Edge AI"* co-financed by
the European Union from the European Regional Development Fund, as part of a programme of the National Centre for Research
and Development (NCBR).

Raw measurement data from the sensor comparison study carried out in the project are openly available on the Polish open
data portal: [dane.gov.pl](https://dane.gov.pl/pl/dataset/4701,wykrywanie-osob-z-pomiarem-temperatury).

> Projekt współfinansowany ze środków Unii Europejskiej w ramach Europejskiego Funduszu Rozwoju Regionalnego,
> Program Operacyjny Inteligentny Rozwój 2014–2020. Tytuł projektu: „Uniwersalne urządzenie IoT zliczające osoby
> oraz monitorujące temperaturę ciała w środkach transportu publicznego i budynkach z wykorzystaniem Edge AI”.

## 🗂 Repository Structure

The repository is meticulously organized to offer intuitive navigation and a clear understanding of the project components:

- `thermal_counter/`: Contains the source code of the Python package, organized in modules and packages.
- `tests/`: Dedicated to unit tests and integration tests, not performed yet.
- `services/`: Contains a bash script enabling the project to work as a systemctl service on a Linux OS.
- `requirements.txt`: Lists all necessary Python package dependencies.
- `.gitignore`: Configured to exclude unnecessary files from Git tracking.
- `LICENSE`: Specifies the open-source license under which the project is released.
- `.github/workflows/`: Contains GitHub Actions workflows for CI/CD processes.
- `pyproject.toml` - Included as a configuration files.

```
thermal-people-counter/
│
├── thermal_counter/
│   ├── __init__.py
│   ├── main.py
│   ├── README.md
│   └── src/
│
├── tests/
│   └── README.md
│   
├── services/
│   └── people_counter.service
│
├── pyproject.toml
└── README.md
```
## 🔧 Prerequirements
The project has been implemented to work on Jetson Nano which is suitable for CUDA optimized computation to perform 
models inference on GPU. The CUDA Toolkit installation process is not described here and need to be configured before 
the project installation and usage. Worth mentioning is also that OpenCV with Cuda support is not required here. 

Jetson Nano supports by default Python 3.6 and the software was run only with this version. 


## ➕ Usage

The *thermal_counter* subdirectory contains whole software code. In the main file, the Yolo 
detector and Sorting models are called as well as the PeopleCounter class responsible for counting detected and tracked 
humans. The initailization is followed by a loop that extracts camera frames and performs inference and counter state updates.

All **models** are included in the *./thermal_counter/models* directory. If you wish to replace any model, you should 
update its name also in the **config.json** located in *./thermal_counter* directory.
Additionally, in the same configuration file, image shape, detector and tracker parameters can be tuned. By default, 
on grabbed frames, detected people are not marked by any bounding boxes but this can be set by changing 
the *visualiation/draw* value. Last parameter in the configuration file corresponding to the camera device. If only one USB 
camera is connected, then it should appear as */dev/video0*. 

Additionally, local Redis has been set up, where most important settings and counter states are stored. There are 
three main keys: counter, settings and general. The first one stores two main values:
- entered: Number of people that entered the space.
- left: Number of people that left the space.

The second one stores settings referring to the counter:
- oneLine: If set to 1, there is a one horizontal line crossing which increments ether entered of left number. If set to 
0, two lines are positioned on the image view and crossing both lines is required to update the state.
- linePosition: Position of the horizontal lines (in percentage unit of an image height).
- clear: Resets the counter state.

The last one, general, stores a key-value: 
- limit - a limit of entering people above which a notification messages is published. 

Using Redis the counter status is published so that the project can be easily integrated with external applications 
subscribing to the published messages.



## 🔧 Installation

The project has been implemented to work on Jetson Nano which by default supports Python3.6. Therefore, all commands below 
are to be typed on the device command prompt.

The first step is to create an environment and install all required packages. 

```
python3 -m venv p36
source p36/bin/activate 
pip3 install -r requirements.txt
```

The second step is to install the Redis as described in [the official page](https://redis.io/docs/latest/operate/oss_and_stack/install/install-redis/install-redis-on-linux/). After the installation process, a Redis keys and values need to be initialized. The Redis settings are explained in the Usage section.
```
redis-cli
hset settings oneLine 1 linePosition 50 clear 0
hset counter entered 0 left 0
hset general limit 1000
```

Next, a connection with a USB camera need to be verified. Unless the camera is listed as video0, it should be updated in 
the configuration file mentioned in previous section.
```
ls /dev/video*
```

Finally, the model can be launched as a system service so that it starts automatically after each device reboot. 
The systemctl service points to a project directory therefore, before copying it, the path should be specified in the *./services/thermal_counter.service* file.
```
sudo cp ./service/thermal_counter.service /etc/systemd/system
sudo systemctl daemon-reload
sudo systemctl enable thermal_counter
sudo systemctl start thermal_counter.service
```

## 📄 License

As a project built using [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) and [Sort](https://github.com/abewley/sort), the repository is released on **AGPL-3.0 License**. 
This official [OSI-approved](https://opensource.org/license) open-source license is perfectly aligned with the goals of students, enthusiasts, and researchers who believe in the 
virtues of open collaboration and shared wisdom. Details are available in the [LICENSE](https://github.com/ultralytics/ultralytics/blob/main/LICENSE) document.

## 📮 Contact Us

For bugs or feature suggestions regarding the project implementation, please lodge an issue via [GitHub Issues](https://github.com/jkrawczyk-apollogic/thermal_people_counter/issues).

## 📮 Contact Ultralytics

For bugs or feature suggestions pertaining to Ultralytics, please lodge an issue via [GitHub Issues](https://github.com/ultralytics/template/issues). 
You're also invited to participate in our [Discord](https://discord.com/invite/ultralytics) community to engage in discussions and seek advice!

<br>
<div align="center">
  <a href="https://github.com/ultralytics"><img src="https://github.com/ultralytics/assets/raw/main/social/logo-social-github.png" width="3%" alt="Ultralytics GitHub"></a>
  <img src="https://github.com/ultralytics/assets/raw/main/social/logo-transparent.png" width="3%" alt="space">
  <a href="https://www.linkedin.com/company/ultralytics/"><img src="https://github.com/ultralytics/assets/raw/main/social/logo-social-linkedin.png" width="3%" alt="Ultralytics LinkedIn"></a>
  <img src="https://github.com/ultralytics/assets/raw/main/social/logo-transparent.png" width="3%" alt="space">
  <a href="https://twitter.com/ultralytics"><img src="https://github.com/ultralytics/assets/raw/main/social/logo-social-twitter.png" width="3%" alt="Ultralytics Twitter"></a>
  <img src="https://github.com/ultralytics/assets/raw/main/social/logo-transparent.png" width="3%" alt="space">
  <a href="https://youtube.com/ultralytics?sub_confirmation=1"><img src="https://github.com/ultralytics/assets/raw/main/social/logo-social-youtube.png" width="3%" alt="Ultralytics YouTube"></a>
  <img src="https://github.com/ultralytics/assets/raw/main/social/logo-transparent.png" width="3%" alt="space">
  <a href="https://www.tiktok.com/@ultralytics"><img src="https://github.com/ultralytics/assets/raw/main/social/logo-social-tiktok.png" width="3%" alt="Ultralytics TikTok"></a>
  <img src="https://github.com/ultralytics/assets/raw/main/social/logo-transparent.png" width="3%" alt="space">
  <a href="https://ultralytics.com/bilibili"><img src="https://github.com/ultralytics/assets/raw/main/social/logo-social-bilibili.png" width="3%" alt="Ultralytics BiliBili"></a>
  <img src="https://github.com/ultralytics/assets/raw/main/social/logo-transparent.png" width="3%" alt="space">
  <a href="https://discord.com/invite/ultralytics"><img src="https://github.com/ultralytics/assets/raw/main/social/logo-social-discord.png" width="3%" alt="Ultralytics Discord"></a>
</div>
