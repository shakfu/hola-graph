set(ADAPTAGRAMS ${CMAKE_SOURCE_DIR}/thirdparty/adaptagrams)
set(PYHOLA_LIB ${ADAPTAGRAMS}/lib)
set(PYHOLA_INCLUDE ${ADAPTAGRAMS}/include)

# Build the _core Python module (WITHOUT_LTO to avoid mismatch with static libs)
pybind11_add_module(_core WITHOUT_LTO pyhola/_core.cpp)

target_compile_features(_core PRIVATE cxx_std_14)

# Ensure LTO is fully disabled - adaptagrams static libs are built without LTO
set_target_properties(_core PROPERTIES INTERPROCEDURAL_OPTIMIZATION FALSE)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(_core PRIVATE -fno-lto)
    target_link_options(_core PRIVATE -fno-lto)
endif()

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
