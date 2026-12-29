#include "apiclient.h"
#include <QJsonDocument>
#include <QNetworkRequest>
#include <QNetworkReply>
#include <QSettings>
#include <QTimer>

ApiClient::ApiClient(QObject *parent)
    : QObject(parent), base(qEnvironmentVariable("FOODIDEA_API_URL",
                            QStringLiteral("http://127.0.0.1:8000")))
{
    // Only the local display name survives a restart. It grants no API access.
    name = QSettings().value("LocalProfile/name").toString();
}

void ApiClient::finish(QString error, bool registered)
{
    pending = false;
    emit busyChanged();
    if (!error.isEmpty()) emit failed(error, registered);
}

void ApiClient::authenticate(bool signup, QString nickname, QString email, QString password)
{
    if (pending) return;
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
        if (code != 200 || token.isEmpty()) {
            if (registered) return finish(tr("Аккаунт создан. Выполните вход."),true);
            if (code == 401) return finish(tr("Неверная почта или пароль."));
            if (code == 422) return finish(tr("Проверьте формат почты и пароль."));
            return finish(tr("Не удалось войти. Проверьте соединение с сервером."));
        }
        access = token;
        refresh = json["refresh_token"].toString();
        send("/users/me",{},[this,registered](int status,QJsonObject profile){
            const auto user = profile["username"].toString();
            if (status != 200 || user.isEmpty()) {
                access.clear();
                refresh.clear();
                return finish(tr("Не удалось загрузить профиль. Попробуйте войти ещё раз."),registered);
            }
            name = user;
            QSettings().setValue("LocalProfile/name",name);
            emit profileChanged();
            finish();
        });
    });
}

void ApiClient::logout()
{
    if (pending) return;
    if (!refresh.isEmpty())
        send("/auth/logout",{{"refresh_token",refresh}},[](int,QJsonObject){});
    access.clear();
    refresh.clear();
    name.clear();
    QSettings().remove("LocalProfile/name");
    emit profileChanged();
}

void ApiClient::send(QString path, QJsonObject body, Callback done)
{
    bool local = base.host()=="127.0.0.1" || base.host()=="localhost";
    if (!base.isValid() || base.host().isEmpty() ||
        !(base.scheme()=="https" || (local && base.scheme()=="http")))
        return done(0,{});
    QUrl url = base;
    url.setPath(path);
    QNetworkRequest req(url);
    req.setAttribute(QNetworkRequest::RedirectPolicyAttribute,QNetworkRequest::ManualRedirectPolicy);
    const bool get = path=="/users/me";
    if (get) req.setRawHeader("Authorization", QByteArray("Bearer ")+access.toUtf8());
    else req.setHeader(QNetworkRequest::ContentTypeHeader,"application/json");
    auto *reply = get ? network.get(req)
        : network.post(req,QJsonDocument(body).toJson(QJsonDocument::Compact));
    QTimer::singleShot(15000,reply,[reply]{ if(reply->isRunning()) reply->abort(); });
    connect(reply,&QNetworkReply::finished,this,[reply,done]{
        const int status = reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();
        const auto json = QJsonDocument::fromJson(reply->readAll()).object();
        reply->deleteLater();
        done(status,json);
    });
}
