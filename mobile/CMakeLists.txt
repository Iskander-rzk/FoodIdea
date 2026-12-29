cmake_minimum_required(VERSION 3.22)
project(FoodIdeaMobile VERSION 1.0 LANGUAGES CXX)

find_package(Qt6 6.12.1 REQUIRED COMPONENTS Quick Qml QuickControls2 Network)
qt_standard_project_setup(REQUIRES 6.12)
set(CMAKE_AUTORCC ON)

qt_add_executable(FoodIdeaMobile
    main.cpp
    apiclient.cpp apiclient.h
    vault.cpp vault.h allergens.h
    foodcontroller.cpp foodcontroller.h
    dish.cpp dish.h
    databasemanager.cpp databasemanager.h
    qml.qrc
)

target_compile_features(FoodIdeaMobile PRIVATE cxx_std_17)
target_link_libraries(FoodIdeaMobile PRIVATE Qt6::Quick Qt6::Qml Qt6::QuickControls2 Qt6::Network)

if(ANDROID)
    set_target_properties(FoodIdeaMobile PROPERTIES
        QT_ANDROID_PACKAGE_SOURCE_DIR "${CMAKE_CURRENT_SOURCE_DIR}/android"
        QT_ANDROID_PACKAGE_NAME "ru.iskander.foodidea"
        QT_ANDROID_APP_NAME "Food Idea"
        QT_ANDROID_APP_ICON "@drawable/icon"
        QT_ANDROID_VERSION_CODE 1
        QT_ANDROID_VERSION_NAME "${PROJECT_VERSION}"
        QT_QML_ROOT_PATH "${CMAKE_CURRENT_SOURCE_DIR}/qml"
    )
endif()


option(FOODIDEA_TESTS "Build desktop integration checks" OFF)
if(FOODIDEA_TESTS AND NOT ANDROID)
    enable_testing()
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    qt_add_executable(FoodChecks tests/check.cpp apiclient.cpp apiclient.h
        foodcontroller.cpp foodcontroller.h dish.cpp databasemanager.cpp)
    target_include_directories(FoodChecks PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})
    target_link_libraries(FoodChecks PRIVATE Qt6::Network Qt6::Core)
    add_test(NAME FoodChecks COMMAND ${Python3_EXECUTABLE}
        ${CMAKE_CURRENT_SOURCE_DIR}/tests/mock.py $<TARGET_FILE:FoodChecks>)
endif()
