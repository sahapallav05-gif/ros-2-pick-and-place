cmake_minimum_required(VERSION 3.8)
project(ur5_portable)

find_package(ament_cmake REQUIRED)

# FORCE INSTALL of the folders you saw
install(DIRECTORY urdf meshes
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
