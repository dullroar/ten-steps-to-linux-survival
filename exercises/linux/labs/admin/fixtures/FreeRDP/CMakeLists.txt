# A small stand-in for the FreeRDP source tree that the book's installrdp script builds.
# The real FreeRDP needs the network, a long build and many X11, audio and codec libraries.
# This project keeps what the script's steps need: a shared library installed in
# /usr/local/lib/freerdp, a program (xfreerdp) that needs it, OpenSSL, and CUnit tests.
cmake_minimum_required(VERSION 3.10)
project(freerdp-standin C)
option(WITH_SSE2 "Accepted for the book's cmake line; the stand-in has no SSE2 code" OFF)
find_package(OpenSSL REQUIRED)
include(CheckIncludeFile)
check_include_file(CUnit/Basic.h HAVE_CUNIT)
# Like the real project, install no RPATH: the program finds its library only through ldconfig.
set(CMAKE_SKIP_INSTALL_RPATH ON)

add_library(freerdp SHARED libfreerdp.c)
set_target_properties(freerdp PROPERTIES VERSION 1.1.0 SOVERSION 1)
target_link_libraries(freerdp PRIVATE OpenSSL::Crypto)

add_executable(xfreerdp xfreerdp.c)
target_link_libraries(xfreerdp PRIVATE freerdp)

if(HAVE_CUNIT)
  add_executable(freerdp-tests tests.c)
  target_link_libraries(freerdp-tests PRIVATE freerdp cunit)
endif()

install(TARGETS freerdp LIBRARY DESTINATION lib/freerdp)
install(TARGETS xfreerdp RUNTIME DESTINATION bin)
