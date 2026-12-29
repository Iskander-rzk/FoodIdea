#include "apiclient.h"
#include "foodcontroller.h"
#include <QGuiApplication>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QtQml/qqml.h>

int main(int argc, char *argv[])
{
    QGuiApplication app(argc, argv);
    app.setApplicationName("FoodIdea");
    app.setOrganizationName("MealApp");

    qmlRegisterType<FoodController>("FoodIdea.Models", 1, 0, "FoodController");
    ApiClient api;
    QString current;
    // Select the data store before QML creates a controller for the new profile.
    QObject::connect(&api, &ApiClient::profileChanged, &app, [&] {
        if (current == api.scope()) return;
        current = api.scope();
        DatabaseManager::instance().switchTo(current.isEmpty() ? "signedOut" : current);
    });
    api.restore();

    QQmlApplicationEngine engine;
    engine.rootContext()->setContextProperty("apiClient", &api);
    engine.load(QUrl(QStringLiteral("qrc:/qml/Main.qml")));
    if (engine.rootObjects().isEmpty()) return 1;
    return app.exec();
}
