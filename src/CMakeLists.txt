set(ADAPTAGRAMS ${CMAKE_SOURCE_DIR}/thirdparty/adaptagrams)
set(PYHOLA_LIB ${ADAPTAGRAMS}/lib)
set(PYHOLA_INCLUDE ${ADAPTAGRAMS}/include)

# pybind11 is already found in the parent CMakeLists.txt

pybind11_add_module(pyhola pyhola.cpp)

set_target_properties(pyhola PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY ${CMAKE_SOURCE_DIR}/src)

target_include_directories(pyhola
    PUBLIC
    ${PYHOLA_INCLUDE}
)

target_link_directories(pyhola
    PUBLIC
    ${PYHOLA_LIB}
)

target_link_libraries(pyhola
    PUBLIC
    ${PYHOLA_LIB}/libavoid.a
    ${PYHOLA_LIB}/libcola.a
    ${PYHOLA_LIB}/libdialect.a
    ${PYHOLA_LIB}/libproject.a
    ${PYHOLA_LIB}/libtopology.a
    ${PYHOLA_LIB}/libvpsc.a
)

