#pragma once
#include <QString>
namespace Vault {
QString load(QString key);
bool save(QString key, QString value);
bool remove(QString key);
}
