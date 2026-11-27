cmake_minimum_required(VERSION 3.20)
project(MicroIRLoopDirectorLoopUnrollPlugin)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(UNIX AND NOT APPLE)
  add_compile_options(--gcc-toolchain=/usr)
  add_link_options(--gcc-toolchain=/usr)
endif()

find_package(LLVM REQUIRED CONFIG)
list(APPEND CMAKE_MODULE_PATH "${LLVM_DIR}")
include(AddLLVM)

set(ONNXRUNTIME_ROOT "$ENV{ONNXRUNTIME_ROOT}")
if(NOT ONNXRUNTIME_ROOT)
  if(UNIX)
    set(ONNXRUNTIME_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/third_party/onnxruntime-linux-x64-1.20.1")
  else()
    set(ONNXRUNTIME_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/third_party/onnxruntime-win-x64")
  endif()
endif()

include_directories(
  ${LLVM_INCLUDE_DIRS}
  ${ONNXRUNTIME_ROOT}/include
)
add_definitions(${LLVM_DEFINITIONS})

# Plugins
add_llvm_pass_plugin(MicroIRLoopDirectorLoopUnroll pass/MicroIRLoopDirectorLoopUnrollPass.cpp)
add_llvm_pass_plugin(MicroIRLoopDirectorProvableUnroll pass/MicroIRLoopDirectorProvablePass.cpp)
add_llvm_pass_plugin(MicroIRLoopDirectorDirectorUnroll pass/MicroIRLoopDirectorDirectorPass.cpp)

target_compile_options(MicroIRLoopDirectorDirectorUnroll PRIVATE -fexceptions)
target_link_directories(MicroIRLoopDirectorDirectorUnroll PRIVATE "${ONNXRUNTIME_ROOT}/lib" /usr/lib/x86_64-linux-gnu /lib/x86_64-linux-gnu)
target_link_libraries(MicroIRLoopDirectorDirectorUnroll PRIVATE onnxruntime)
set_target_properties(MicroIRLoopDirectorDirectorUnroll PROPERTIES
  BUILD_RPATH "${ONNXRUNTIME_ROOT}/lib"
  INSTALL_RPATH "${ONNXRUNTIME_ROOT}/lib"
)
