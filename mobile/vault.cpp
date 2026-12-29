#include "vault.h"
#ifdef Q_OS_ANDROID
#include <QJniObject>
#include <QCoreApplication>
static QString request(QString op, QString key, QString value = {}) {
    auto ctx = QNativeInterface::QAndroidApplication::context();
    auto result = QJniObject::callStaticObjectMethod("ru/iskander/foodidea/Vault","run",
        "(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;",
        ctx.object(), QJniObject::fromString(op).object<jstring>(),
        QJniObject::fromString(key).object<jstring>(),QJniObject::fromString(value).object<jstring>());
    return result.isValid() ? result.toString() : QString();
}
#else
#include <QProcess>
static QString request(QString op, QString key, QString value = {}) {
    QProcess tool;
    QStringList args{op};
    if (op=="store") args << "--label=FoodIdea session";
    args << "application" << "FoodIdea" << "server" << key;
    tool.start("/usr/bin/secret-tool",args);
    if (!tool.waitForStarted(1000)) return {};
    if (op=="store") tool.write(value.toUtf8());
    tool.closeWriteChannel();
    if (!tool.waitForFinished(4000) || tool.exitStatus()!=QProcess::NormalExit || tool.exitCode()!=0) return {};
    return op=="lookup" ? QString::fromUtf8(tool.readAllStandardOutput()).trimmed() : QStringLiteral("ok");
}
#endif
QString Vault::load(QString key) {return request("lookup",key);}
bool Vault::save(QString key, QString value) {return request("store",key,value)=="ok";}
bool Vault::remove(QString key) {return request("clear",key)=="ok";}
