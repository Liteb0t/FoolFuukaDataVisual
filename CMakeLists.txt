CMAKE_MINIMUM_REQUIRED(VERSION 3.28 FATAL_ERROR)

project(dmp_archival
  LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(dmp_archival)

find_package(SQLite3) # CMake >= 4.3
if(NOT TARGET SQLite3::SQLite3) # CMake < 4.3
  add_library(SQLite3::SQLite3 ALIAS SQLite::SQLite3)
endif()

target_compile_definitions(dmp_archival PUBLIC FUZEDBI_SQLITE)
target_compile_definitions(dmp_archival PUBLIC FUZEDBI_DB="sqlite")
target_link_libraries(dmp_archival PUBLIC SQLite3::SQLite3)

find_package(nlohmann_json)

target_link_libraries(dmp_archival
  PRIVATE
    nlohmann_json::nlohmann_json
)
target_sources(dmp_archival
  PRIVATE
    main.cpp
  PUBLIC
    FILE_SET CXX_MODULES
    BASE_DIRS
      ${CMAKE_CURRENT_SOURCE_DIR}
    FILES
      FuzeDBI.cppm
)
