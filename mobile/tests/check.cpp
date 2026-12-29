#include "apiclient.h"
#include "foodcontroller.h"
#include "vault.h"
#include "allergens.h"
#include <QCoreApplication>
#include <QSettings>
#include <QTemporaryDir>
#include <QElapsedTimer>
#include <QThread>
#include <stdexcept>
#define CHECK(x) if (!(x)) throw std::runtime_error(#x)
static QString dataInMemory;
QString Vault::load(QString) {return dataInMemory;}
bool Vault::save(QString,QString v) {dataInMemory=v;return true;}
bool Vault::remove(QString) {dataInMemory.clear();return true;}

static void wait(ApiClient &api) {
    QElapsedTimer clock;
    clock.start();
    while(api.busy() && clock.elapsed()<5000) {
        QCoreApplication::processEvents();
        QThread::msleep(5);
    }
    CHECK(!api.busy());
}

int main(int argc,char **argv) {
    QTemporaryDir tmp;
    CHECK(tmp.isValid());
    qputenv("XDG_CONFIG_HOME",tmp.path().toUtf8());
    QCoreApplication app(argc,argv);
    app.setOrganizationName("FoodIdeaTests");
    CHECK(qgetenv("FOODIDEA_API_URL").startsWith("http://127.0.0.1:"));
    auto &db=DatabaseManager::instance();
    ApiClient api;
    api.guest();
    CHECK(api.state()=="guest");
    db.switchTo(api.scope());
    {
        FoodController f;
        f.addProduct("Киви");
        f.toggleFavorite(1);
        f.addDish("Тест",0,"",100,1,2,3,"киви","");
        CHECK(f.recipeCount()==11);
        f.addExcludedProduct("Яйца",true);
        CHECK(f.isExcluded(2) && f.isExcluded(11));
        CHECK(!f.isExcluded(1));
        f.addExcludedProduct("Молоко",true);
        CHECK(f.isExcluded(3) && f.isExcluded(8));
        CHECK(!Ingredients::matches("рис","ирис"));
        f.addExcludedProduct("неизвестно",true);
        for(auto item:f.today()) { CHECK(item.toMap()["id"].toInt()==-1); }
    }
    for(QString id:{"user1","user2","guest"}) {
        db.switchTo(id);
        FoodController f;
        CHECK(f.products().contains("Киви")==(id=="guest"));
        CHECK(f.isFavorite(1)==(id=="guest"));
        CHECK(f.recipeCount()==(id=="guest"?11:10));
        CHECK(f.excludedProducts().isEmpty()==(id!="guest"));
        if(id=="user1") f.addProduct("Авокадо");
        else { CHECK(!f.products().contains("Авокадо")); }
    }
    api.logout();
    CHECK(api.state()=="signedOut");
    api.authenticate(true,"tester","user@example.org","123456789");
    wait(api);
    CHECK(api.state()=="online" && api.scope().endsWith("-17"));
    auto scope=api.scope();
    ApiClient second;
    second.restore();
    wait(second);
    CHECK(second.state()=="online" && second.scope()==scope && dataInMemory.contains(QString(64,'b')));
    second.renew();wait(second);
    CHECK(second.state()=="offline" && second.scope()==scope);
    second.renew();wait(second);
    CHECK(second.state()=="online");
    second.renew();wait(second);
    CHECK(second.state()=="signedOut" && dataInMemory.isEmpty());
    qInfo("PASS guest / isolation / allergens / login / restore / rotation / offline / reconnect / revoked");
}
