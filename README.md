# virtual-robot-encoders

Módulo educativo ROS 2 Jazzy 0.2.0. Ubuntu Server 24.04 ARM64 y Python 3.12. Requiere servidor `ros2-virtual-lab` con protocolo V2; V0.1 permanece disponible para el cliente antiguo.

## 1. Objetivo del paquete

Interpreta ticks exactos y publica conteos didácticos y articulaciones estampadas.

## 2. Función dentro del robot

source_ticks_per_rev describe el simulador; output_ticks_per_rev solo cuantiza la interpretación. Los ángulos publicados no tienen más resolución que los ticks de salida.

## 3. Diagrama de comunicación

```text
Connection /hw/encoder_raw → Encoders → /encoders y /joint_states
```

## 4. Dependencias y requisitos previos

Requiere virtual-robot-interfaces y Connection para datos; sensor_msgs y std_msgs. Antes clone también `virtual-robot-interfaces`. En la Raspberry cargue solo `/opt/ros/jazzy/setup.bash` antes de compilar. No cargue simultáneamente el workspace V0.1.

## 5. Tópicos publicados

/encoders — std_msgs/msg/Int64MultiArray, orden izquierdo/derecho; /joint_states — sensor_msgs/msg/JointState con stamp de simulación, posición rad y velocidad rad/s.

## 6. Tópicos suscritos

/hw/encoder_raw — virtual_robot_interfaces/msg/EncoderRaw.

## 7. Parámetros

source_ticks_per_rev, output_ticks_per_rev, left_direction, right_direction, left_joint_name y right_joint_name. Los valores iniciales están en `config/` cuando corresponde. La configuración física integrada reside en `virtual-robot-description/config/robot.yaml`.

## 8. Descarga mediante git clone

En una terminal **Linux de la Raspberry**:

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws
git clone https://github.com/ccFierro/virtual-robot-encoders.git src/virtual-robot-encoders
```

Para Interfaces revise la matriz de dependencias de la guía general antes de compilar.

## 9. Instalación de dependencias mediante rosdep

Desde `~/ros2_ws`:

```bash
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src --ignore-src -y
rosdep check --from-paths src --ignore-src
```

No continúe si `rosdep check` informa una dependencia sin resolver.

## 10. Compilación mediante colcon

Desde `~/ros2_ws`:

```bash
colcon build --symlink-install --packages-select virtual_robot_encoders
```

## 11. Carga del workspace

En **cada nueva terminal Linux**:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
```

No se añade `~/ros2_ws/install/setup.bash` a `.bashrc`: el docente ejecuta `source` conscientemente.

## 12. Ejecución

Con el entorno anterior cargado y desde `~/ros2_ws`:

```bash
ros2 launch virtual_robot_encoders encoders.launch.py
```

Los nodos que aportan datos deben permanecer activos en otras terminales.

## 13. Comprobación de funcionamiento

En otra terminal Linux, tras cargar el entorno:

```bash
ros2 topic echo --once /encoders
ros2 topic echo --once /joint_states
ros2 topic info /hw/encoder_raw -v
```

## 14. Comandos de diagnóstico

Desde `~/ros2_ws`:

```bash
ros2 node list
ros2 topic list
ros2 pkg prefix virtual_robot_encoders
```

Compruebe también el estado del servidor Windows y `bash ~/ros2-virtual-lab/scripts/check_connection.sh 192.168.1.130 8765` si conserva el repositorio principal en la Raspberry.

## 15. Ejercicio breve de configuración

Cambie output_ticks_per_rev a 1024 y compare los conteos, sin alterar source_ticks_per_rev=4096.

## 16. Errores frecuentes

Si no aparecen datos, revise Connection y virtual-robot-interfaces. Direcciones válidas: +1 o -1. Si `ros2 pkg prefix` no encuentra el paquete, vuelva a compilar y a ejecutar `source ~/ros2_ws/install/setup.bash`. No use `set -u` mientras carga los setup de ROS 2 Jazzy.
