#pragma once
#include <QNetworkAccessManager>
#include <QJsonObject>
#include <QUrl>
#include <functional>

class ApiClient : public QObject {
    Q_OBJECT
    Q_PROPERTY(bool busy READ busy NOTIFY busyChanged)
    Q_PROPERTY(QString username READ username NOTIFY profileChanged)
    Q_PROPERTY(bool offline READ offline NOTIFY profileChanged)
public:
    explicit ApiClient(QObject *parent = nullptr);
    bool busy() const { return pending; }
    QString username() const { return name; }
    bool offline() const { return access.isEmpty(); }
    Q_INVOKABLE void authenticate(bool signup, QString nickname, QString email, QString password);
    Q_INVOKABLE void logout();
signals:
    void busyChanged();
    void profileChanged();
    void failed(QString message, bool registered);
private:
    using Callback = std::function<void(int,QJsonObject)>;
    void send(QString path, QJsonObject body, Callback done);
    void login(QJsonObject credentials, bool registered);
    void finish(QString error = {}, bool registered = false);
    QNetworkAccessManager network;
    QUrl base;
    QString name,access,refresh;
    bool pending = false;
};
