cmake_minimum_required(VERSION 3.18...3.30)

project(hola-graph VERSION "${SKBUILD_PROJECT_VERSION}" LANGUAGES CXX)

# Build adaptagrams if not present. Plain CMake and git, not scripts/setup.sh,
# so the build needs no bash or make on Windows.
set(ADAPTAGRAMS_DIR "${CMAKE_SOURCE_DIR}/thirdparty/adaptagrams")
set(ADAPTAGRAMS_SRC "${CMAKE_SOURCE_DIR}/build/adaptagrams")

function(adaptagrams_run)
    execute_process(COMMAND ${ARGN} RESULT_VARIABLE result)
    if(NOT result EQUAL 0)
        message(FATAL_ERROR "adaptagrams setup failed: ${ARGN}")
    endif()
endfunction()

if(NOT EXISTS "${ADAPTAGRAMS_DIR}")
    find_package(Git REQUIRED)

    file(STRINGS "${CMAKE_SOURCE_DIR}/scripts/adaptagrams.commit"
         ADAPTAGRAMS_COMMIT LIMIT_COUNT 1)
    # Present only after checkout, so a fetch that failed is retried.
    if(NOT EXISTS "${ADAPTAGRAMS_SRC}/CMakeLists.txt")
        message(STATUS "Fetching adaptagrams ${ADAPTAGRAMS_COMMIT}")
        adaptagrams_run("${GIT_EXECUTABLE}" init -q "${ADAPTAGRAMS_SRC}")
        # autocrlf=false keeps LF sources, so the LF patches apply on Windows.
        adaptagrams_run("${GIT_EXECUTABLE}" -C "${ADAPTAGRAMS_SRC}"
            config core.autocrlf false)
        adaptagrams_run("${GIT_EXECUTABLE}" -C "${ADAPTAGRAMS_SRC}"
            fetch -q --depth 1 https://github.com/shakfu/adaptagrams.git
            "${ADAPTAGRAMS_COMMIT}")
        adaptagrams_run("${GIT_EXECUTABLE}" -C "${ADAPTAGRAMS_SRC}"
            checkout -q --detach FETCH_HEAD)
    endif()

    # An existing clone may hold local commits, so report a mismatch only.
    execute_process(
        COMMAND "${GIT_EXECUTABLE}" -C "${ADAPTAGRAMS_SRC}" rev-parse HEAD
        OUTPUT_VARIABLE ADAPTAGRAMS_HEAD OUTPUT_STRIP_TRAILING_WHITESPACE)
    if(NOT ADAPTAGRAMS_HEAD STREQUAL ADAPTAGRAMS_COMMIT)
        message(WARNING "build/adaptagrams is at ${ADAPTAGRAMS_HEAD}, not the "
            "pinned ${ADAPTAGRAMS_COMMIT}. Delete it to fetch the pinned commit.")
    endif()

    # Reset tracked files first: a clone patched by an older patch set
    # would otherwise fail to take the current one.
    adaptagrams_run("${GIT_EXECUTABLE}" -C "${ADAPTAGRAMS_SRC}" checkout -- .)
    file(GLOB ADAPTAGRAMS_PATCHES "${CMAKE_SOURCE_DIR}/scripts/patches/*.patch")
    list(SORT ADAPTAGRAMS_PATCHES)
    foreach(patch IN LISTS ADAPTAGRAMS_PATCHES)
        message(STATUS "Applying ${patch}")
        adaptagrams_run("${GIT_EXECUTABLE}" -C "${ADAPTAGRAMS_SRC}" apply "${patch}")
    endforeach()

    # Build adaptagrams with this build's generator and toolchain, so MSVC,
    # MinGW and macOS arch settings match the extension module.
    set(ADAPTAGRAMS_ARGS -G "${CMAKE_GENERATOR}")
    if(CMAKE_GENERATOR_PLATFORM)
        list(APPEND ADAPTAGRAMS_ARGS -A "${CMAKE_GENERATOR_PLATFORM}")
    endif()
    if(CMAKE_GENERATOR_TOOLSET)
        list(APPEND ADAPTAGRAMS_ARGS -T "${CMAKE_GENERATOR_TOOLSET}")
    endif()
    set(forwarded CMAKE_MAKE_PROGRAM CMAKE_OSX_ARCHITECTURES
                  CMAKE_OSX_DEPLOYMENT_TARGET)
    if(NOT CMAKE_GENERATOR MATCHES "Visual Studio")
        list(APPEND forwarded CMAKE_CXX_COMPILER)
    endif()
    foreach(var IN LISTS forwarded)
        if(${var})
            # Escape ';' so a list value such as "arm64;x86_64" stays one argument.
            string(REPLACE ";" "\;" value "${${var}}")
            list(APPEND ADAPTAGRAMS_ARGS "-D${var}=${value}")
        endif()
    endforeach()

    # -O3 without -DNDEBUG: a failed adaptagrams assertion must stop, not
    # continue with invalid state. MSVC assertions need MFC, so leave it alone.
    if(NOT MSVC)
        list(APPEND ADAPTAGRAMS_ARGS -DCMAKE_BUILD_TYPE=Release
             -DCMAKE_CXX_FLAGS_RELEASE=-O3)
    endif()

    message(STATUS "Building adaptagrams")
    adaptagrams_run("${CMAKE_COMMAND}" -S "${ADAPTAGRAMS_SRC}"
        -B "${ADAPTAGRAMS_SRC}/build" ${ADAPTAGRAMS_ARGS})
    adaptagrams_run("${CMAKE_COMMAND}" --build "${ADAPTAGRAMS_SRC}/build"
        --config Release --parallel)
    adaptagrams_run("${CMAKE_COMMAND}" --install "${ADAPTAGRAMS_SRC}/build"
        --config Release --prefix "${ADAPTAGRAMS_DIR}")
endif()

# Set default build type
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Choose the type of build." FORCE)
    set_property(CACHE CMAKE_BUILD_TYPE PROPERTY STRINGS "Debug" "Release" "MinSizeRel" "RelWithDebInfo")
endif()

# Find Python and pybind11
find_package(Python 3.10 COMPONENTS Interpreter Development.Module REQUIRED)
find_package(pybind11 CONFIG REQUIRED)

# Add source subdirectory
add_subdirectory(src)
