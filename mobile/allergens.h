#pragma once
#include <QStringList>
#include <QRegularExpression>
#include <QHash>

namespace Ingredients {
inline QString key(QString s)
{
    s=s.simplified().toLower().replace("ё","е");
    static const QRegularExpression amount(R"(\s+\d+([.,]\d+)?\s*(%|г|мл|шт)?$)");
    s.remove(amount);
    // Canonical IDs for the bundled catalogue. No substring matches.
    static const QHash<QString,QString> ids=[] {
        QHash<QString,QString> table;
        const QStringList rows={
            "egg|яйцо|яйца|яйцо куриное|куриное яйцо|куриные яйца|яичный белок|желток",
            "milk|молоко|молочные продукты|молочка|лактоза|молочный белок|сливки|творог|йогурт|греческий йогурт|сыр|сметана|кефир",
            "nut|орехи|орех|грецкий орех|грецкие орехи|миндаль|фундук|кешью",
            "peanut|арахис|арахисовая паста|арахисовое масло",
            "fish|рыба|треска|филе трески|тунец|тунец консервированный",
            "oat|овес|овсянка|овсяные хлопья|глютен",
            "tomato|томат|томаты|помидор|помидоры",
            "apple|яблоко|яблоки","chicken|курица|куриная грудка|куриное филе",
            "cucumber|огурец|огурцы","rice|рис","buckwheat|гречка|гречневая крупа",
            "berry|клубника|ягоды","honey|мед","water|вода","salt|соль",
            "onion|лук","broccoli|брокколи","lemon|лимон","dill|укроп"
        };
        for (auto row:rows) {
            auto fields=row.split('|');
            auto id=fields.takeFirst();
            for (const auto &word:fields) table.insert(word,id);
        }
        return table;
    }();
    return ids.value(s,"unknown:"+s);
}
inline bool matches(const QString &a,const QString &b,bool allergy=false)
{
    const auto x=key(a),y=key(b);
    if (allergy && (x.startsWith("unknown:") || y.startsWith("unknown:"))) return true;
    return x==y || (x=="nut" && y=="peanut");
}
}
