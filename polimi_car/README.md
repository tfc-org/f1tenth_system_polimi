# polimi_car

Our car's hardware as ROS topics. A driving stack that reads these topics needs nothing else from this repo.

| Hardware | Program | What it publishes |
|---|---|---|
| Orbbec Pulsar SL450 (LiDAR) | `orbbec_camera` | `/scan`, frame `laser` |
| Orbbec Gemini 335L (camera and IMU) | `orbbec_camera` | `/camera/color/image_raw` with its compressed twins and `camera_info`, `/camera/gyro_accel/sample`, and the frames below `camera_link` |
| Gamepad on the Jetson | `joy_node`, with `f1tenth_stack`'s `joy_teleop.yaml` or your own file | `/joy` |
| VESC (motor, steering, `/odom`) | planned, when the car is built | |

Not here: where the sensors sit on the car (`base_link` to `laser` and to `camera_link`), the mux and the teleop. They belong to the stack.

## Run

```bash
ros2 launch polimi_car hardware.launch.py lidar_ip:=192.168.213.100 lidar_rate:=40 camera_config:=<file>
```

| Argument | What it is |
|---|---|
| `lidar_ip` | The LiDAR's address |
| `lidar_rate` | Scans per second |
| `camera_config` | A YAML file with arguments of the camera driver's launch file, one `name: value` per line. The list: `ros2 launch orbbec_camera gemini_330_series.launch.py --show-args` |
| `joy_config` | Optional. A YAML file with `joy_node`'s parameters, in a block named `joy`. Without it: `f1tenth_stack`'s `joy_teleop.yaml` |

The first three have no default, so a forgotten one stops the launch. Our car's values are in [`f1tenth_polimi`](https://github.com/tfc-org/f1tenth_polimi), whose `car.launch.py` starts this file.

- **A name the camera driver does not know** stops the launch, and the message says which. The driver alone would ignore it in silence. A wrong value is not checked: see the driver's log.
- **A `joy_config` that is missing, or has no `joy` block,** stops the launch, and the message names the file. `joy_node` alone would run on its own defaults.
- **After a crash** `joy_node` starts again alone. The two Orbbec drivers do not, since their launch files have no such option.

## Tests

```bash
python3 -m pytest test -q
```

They run without ROS. Style and types: `ruff check .` and `mypy`, from this folder; `mypy` needs ROS installed.
