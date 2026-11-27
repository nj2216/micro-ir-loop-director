cmake_minimum_required(VERSION 3.20)
project(MicroIRLoopDirectorIRDirectorPlugin)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_compile_options(--gcc-toolchain=/usr)
add_link_options(--gcc-toolchain=/usr -L/usr/lib/x86_64-linux-gnu -L/lib/x86_64-linux-gnu -L/home/jeevan/miniforge3/envs/micro-ir-llvm-loop-director/lib)

find_package(LLVM REQUIRED CONFIG)
list(APPEND CMAKE_MODULE_PATH "${LLVM_DIR}")
include(AddLLVM)

set(ONNXRUNTIME_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/third_party/onnxruntime-linux-x64-1.20.1")

include_directories(
  ${LLVM_INCLUDE_DIRS}
  ${CMAKE_CURRENT_SOURCE_DIR}/include
  ${ONNXRUNTIME_ROOT}/include
)
add_definitions(${LLVM_DEFINITIONS})

add_llvm_pass_plugin(MicroIRLoopDirectorIRDirector pass/MicroIRLoopDirectorIRDirectorPass.cpp)
target_include_directories(MicroIRLoopDirectorIRDirector PRIVATE
  ${CMAKE_CURRENT_SOURCE_DIR}/include
  ${ONNXRUNTIME_ROOT}/include
)
target_compile_options(MicroIRLoopDirectorIRDirector PRIVATE -fexceptions)
target_link_directories(MicroIRLoopDirectorIRDirector PRIVATE "${ONNXRUNTIME_ROOT}/lib" /usr/lib/x86_64-linux-gnu /lib/x86_64-linux-gnu)
target_link_libraries(MicroIRLoopDirectorIRDirector PRIVATE onnxruntime)
set_target_properties(MicroIRLoopDirectorIRDirector PROPERTIES
  BUILD_RPATH "${ONNXRUNTIME_ROOT}/lib"
  INSTALL_RPATH "${ONNXRUNTIME_ROOT}/lib"
)

add_llvm_pass_plugin(MicroIRLoopDirectorRLCD pass/MicroIRLoopDirectorRLCDPass.cpp)
target_include_directories(MicroIRLoopDirectorRLCD PRIVATE
  ${CMAKE_CURRENT_SOURCE_DIR}/include
  ${ONNXRUNTIME_ROOT}/include
)
target_compile_options(MicroIRLoopDirectorRLCD PRIVATE -fexceptions)
target_link_directories(MicroIRLoopDirectorRLCD PRIVATE "${ONNXRUNTIME_ROOT}/lib" /usr/lib/x86_64-linux-gnu /lib/x86_64-linux-gnu)
target_link_libraries(MicroIRLoopDirectorRLCD PRIVATE onnxruntime)
set_target_properties(MicroIRLoopDirectorRLCD PROPERTIES
  BUILD_RPATH "${ONNXRUNTIME_ROOT}/lib"
  INSTALL_RPATH "${ONNXRUNTIME_ROOT}/lib"
)

