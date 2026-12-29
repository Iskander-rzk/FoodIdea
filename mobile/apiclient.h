#pragma once
#include <QNetworkAccessManager>
#include <QJsonObject>
#include <QUrl>
#include <QTimer>
#include <functional>

class ApiClient : public QObject {
    Q_OBJECT
    Q_PROPERTY(QString state READ state NOTIFY profileChanged)
    Q_PROPERTY(bool remembered READ remembered NOTIFY profileChanged)
    Q_PROPERTY(bool busy READ busy NOTIFY busyChanged)
    Q_PROPERTY(QString username READ username NOTIFY profileChanged)
    Q_PROPERTY(bool offline READ offline NOTIFY profileChanged)
public:
    explicit ApiClient(QObject *parent = nullptr);
    QString state() const { return mode; }
    QString scope() const { return account; }
    bool remembered() const { return saved; }
    Q_INVOKABLE void guest();
    void restore();
    Q_INVOKABLE void renew();
    bool busy() const { return pending; }
    QString username() const { return name; }
    bool offline() const { return access.isEmpty(); }
    Q_INVOKABLE void authenticate(bool signup, QString nickname, QString email, QString password);
    Q_INVOKABLE void logout();
    Q_INVOKABLE void requestNutrition(QString method, QJsonObject data);
signals:
    void nutritionResult(QString method, int status, QJsonObject data);
    void busyChanged();
    void profileChanged();
    void failed(QString message, bool registered);
private:
    using Callback = std::function<void(int,QJsonObject)>;
    void send(QString path, QJsonObject body, Callback done, QByteArray method = {});
    quint64 sessionEpoch = 0;
    void login(QJsonObject credentials, bool registered);
    void finish(QString error = {}, bool registered = false);
    QNetworkAccessManager network;
    QUrl base;
    QString name,access,refresh;
    QString mode="signedOut", account, serverKey, slotKey;
    bool saved=false;
    QTimer timer;
    void persist();
    void schedule();
    void reset();
    bool pending = false;
};
