set(ADAPTAGRAMS ${CMAKE_SOURCE_DIR}/thirdparty/adaptagrams)
set(PYHOLA_LIB ${ADAPTAGRAMS}/lib)
set(PYHOLA_INCLUDE ${ADAPTAGRAMS}/include)

# Build the _core Python module
pybind11_add_module(_core pyhola/_core.cpp)

target_compile_features(_core PRIVATE cxx_std_14)

# Disable LTO - adaptagrams static libs are built without LTO
set_target_properties(_core PROPERTIES INTERPROCEDURAL_OPTIMIZATION FALSE)

target_include_directories(_core
    PRIVATE
    ${PYHOLA_INCLUDE}
)

target_link_libraries(_core
    PRIVATE
    ${PYHOLA_LIB}/libavoid.a
    ${PYHOLA_LIB}/libcola.a
    ${PYHOLA_LIB}/libdialect.a
    ${PYHOLA_LIB}/libproject.a
    ${PYHOLA_LIB}/libtopology.a
    ${PYHOLA_LIB}/libvpsc.a
)

# Install the extension module (scikit-build-core handles the destination)
install(TARGETS _core LIBRARY DESTINATION .)
