#include "apiclient.h"
#include <QJsonDocument>
#include <QNetworkRequest>
#include <QNetworkReply>
#include <QSettings>
#include <QTimer>
#include <QCryptographicHash>
#include <QDateTime>
#include "vault.h"

ApiClient::ApiClient(QObject *parent)
    : QObject(parent), base(qEnvironmentVariable("FOODIDEA_API_URL",
                            QStringLiteral("http://127.0.0.1:8000")))
{
    serverKey = QCryptographicHash::hash(base.toEncoded(), QCryptographicHash::Sha256).toHex();
    slotKey = "Session/" + serverKey;
    timer.setSingleShot(true);
    connect(&timer,&QTimer::timeout,this,&ApiClient::renew);
}

void ApiClient::finish(QString error, bool registered)
{
    pending = false;
    emit busyChanged();
    if (!error.isEmpty()) emit failed(error, registered);
}

void ApiClient::authenticate(bool signup, QString nickname, QString email, QString password)
{
    if (pending || mode!="signedOut") return;
    nickname = nickname.trimmed();
    email = email.trimmed();
    if (signup && (nickname.toUcs4().size() < 3 || nickname.toUcs4().size() > 50))
        return finish(tr("Введите ник от 3 до 50 символов."));
    if (!email.contains('@') || password.toUcs4().size() < 8)
        return finish(tr("Проверьте почту и пароль (минимум 8 символов)."));
    pending = true;
    emit busyChanged();
    QJsonObject credentials{{"email",email},{"password",password}};
    if (!signup) return login(credentials,false);
    auto body = credentials;
    body.insert("username",nickname);
    send("/auth/register",body,[this,credentials](int code,QJsonObject json){
        if (code == 201) return login(credentials,true);
        if (code == 409) return finish(json["detail"].toString(tr("Ник или почта уже заняты.")));
        if (code == 422) return finish(tr("Проверьте данные для регистрации."));
        finish(tr("Не удалось подтвердить регистрацию. Проверьте соединение и попробуйте войти."));
    });
}

void ApiClient::login(QJsonObject credentials, bool registered)
{
    send("/auth/login",credentials,[this,registered](int code,QJsonObject json){
        const auto token = json["access_token"].toString();
        if (code != 200 || token.isEmpty() || json["refresh_token"].toString().size()!=64) {
            if (registered) return finish(tr("Аккаунт создан. Выполните вход."),true);
            if (code == 401) return finish(tr("Неверная почта или пароль."));
            if (code == 422) return finish(tr("Проверьте формат почты и пароль."));
            return finish(tr("Не удалось войти. Проверьте соединение с сервером."));
        }
        access = token;
        refresh = json["refresh_token"].toString();
        send("/users/me",{},[this,registered](int status,QJsonObject profile){
            const auto user = profile["username"].toString();
            if (status != 200 || user.isEmpty() || profile["id"].toInt()<=0) {
                send("/auth/logout",{{"refresh_token",refresh}},[](int,QJsonObject){});
                access.clear();
                refresh.clear();
                return finish(tr("Не удалось загрузить профиль. Попробуйте войти ещё раз."),registered);
            }
            name = user;
            account = serverKey + "-" + QString::number(profile["id"].toInt());
            mode = "online";
            persist();
            schedule();
            emit profileChanged();
            finish();
        });
    });
}

void ApiClient::send(QString path, QJsonObject body, Callback done, QByteArray method)
{
    bool local = base.host()=="127.0.0.1" || base.host()=="localhost";
    if (!base.isValid() || base.host().isEmpty() ||
        !(base.scheme()=="https" || (local && base.scheme()=="http")))
        return done(0,{});
    QUrl url = base;
    url.setPath(path);
    QNetworkRequest req(url);
    req.setAttribute(QNetworkRequest::RedirectPolicyAttribute,QNetworkRequest::ManualRedirectPolicy);
    if (method.isEmpty()) method = path == "/users/me" ? "GET" : "POST";
    if (path == "/users/me" || path == "/users/me/profile")
        req.setRawHeader("Authorization", QByteArray("Bearer ") + access.toUtf8());
    QNetworkReply *reply = nullptr;
    if (method == "GET") reply = network.get(req);
    else if (method == "DELETE") reply = network.deleteResource(req);
    else {
        req.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");
        const auto payload = QJsonDocument(body).toJson(QJsonDocument::Compact);
        reply = method == "PATCH" ? network.sendCustomRequest(req, "PATCH", payload)
                                  : network.post(req, payload);
    }
    QTimer::singleShot(15000,reply,[reply]{ if(reply->isRunning()) reply->abort(); });
    connect(reply,&QNetworkReply::finished,this,[reply,done]{
        const int status = reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();
        const auto json = QJsonDocument::fromJson(reply->readAll()).object();
        reply->deleteLater();
        done(status,json);
    });
}

void ApiClient::guest()
{
    if (pending || mode!="signedOut") return;
    account="guest";
    name=tr("Гость");
    mode="guest";
    emit profileChanged();
}

void ApiClient::persist()
{
    QJsonObject data{{"name",name},{"account",account},{"refresh",refresh}};
    saved = Vault::save(serverKey, QString::fromUtf8(QJsonDocument(data).toJson(QJsonDocument::Compact)));
    QSettings().setValue(slotKey,saved);
}

void ApiClient::restore()
{
    if (!QSettings().value(slotKey,false).toBool()) return;
    const auto data=QJsonDocument::fromJson(Vault::load(serverKey).toUtf8()).object();
    if (data["refresh"].toString().size()!=64 ||
        !data["account"].toString().startsWith(serverKey+"-")) return;
    name=data["name"].toString();
    account=data["account"].toString();
    refresh=data["refresh"].toString();
    saved=true;
    mode="loading";
    emit profileChanged();
    renew();
}

void ApiClient::schedule()
{
    // exp is a scheduling hint only. The API validates the signature.
    auto payload=QByteArray::fromBase64(access.section('.',1,1).toUtf8(), QByteArray::Base64UrlEncoding);
    auto expires=QJsonDocument::fromJson(payload).object()["exp"].toInteger();
    auto remaining=expires-QDateTime::currentSecsSinceEpoch();
    timer.start(int(qBound<qint64>(1LL, remaining>120 ? remaining-60 : remaining/2, 86400LL))*1000);
}

void ApiClient::renew()
{
    if (pending || refresh.isEmpty()) return;
    timer.stop();
    pending=true;
    emit busyChanged();
    send("/auth/refresh",{{"refresh_token",refresh}},[this](int code,QJsonObject json){
        if (code==401 || code==403 || code==422) {
            reset();
            finish();
            return;
        }
        auto next=json["refresh_token"].toString();
        auto jwt=json["access_token"].toString();
        if (code!=200 || next.size()!=64 || jwt.isEmpty()) {
            access.clear();
            mode="offline";
            timer.start(60000);
        } else {
            access=jwt;
            refresh=next;
            mode="online";
            persist();
            schedule();
        }
        emit profileChanged();
        finish();
    });
}

void ApiClient::reset()
{
    ++sessionEpoch;
    timer.stop();
    if (account!="guest") {
        QSettings().remove(slotKey);
        Vault::remove(serverKey);
    }
    access.clear();
    refresh.clear();
    account.clear();
    name.clear();
    saved=false;
    mode="signedOut";
    emit profileChanged();
}

void ApiClient::requestNutrition(QString method, QJsonObject data)
{
    if (mode != "online" || access.isEmpty() ||
        (method != "GET" && method != "POST" && method != "PATCH" && method != "DELETE")) {
        emit nutritionResult(method, 0, {});
        return;
    }
    const auto epoch = sessionEpoch;
    send("/users/me/profile", data, [this, epoch, method](int status, QJsonObject json) {
        if (epoch != sessionEpoch) return;
        if (status >= 200 && status < 300 && method != "DELETE" &&
            (json.value("user_id").toInt() <= 0 ||
             serverKey + "-" + QString::number(json.value("user_id").toInt()) != account)) {
            emit nutritionResult(method, 0, {});
            return;
        }
        emit nutritionResult(method, status, json);
    }, method.toLatin1());
}

void ApiClient::logout()
{
    if (pending) return;
    auto old=refresh;
    reset();
    if (!old.isEmpty()) {
        pending=true;
        emit busyChanged();
        send("/auth/logout",{{"refresh_token",old}},[this](int code,QJsonObject){
            finish(code==204 ? QString() : tr("Вы вышли на устройстве. Сервер не подтвердил отзыв сессии."));
        });
    }
}
