---
title: "Интеграция с web-сервером"
description: "В этом разделе содержатся сведения о том, как интегрировать dbPager Server в виде модуля расширения в популярные web-серверы, такие как Apache HTTP Server или Microsoft IIS."
---

> В этом разделе содержатся сведения о том, как интегрировать dbPager Server в виде модуля расширения в популярные web-серверы, такие как Apache HTTP Server или Microsoft IIS.

## Введение {#overview}

Приложение dbPager Server представлено в нескольких вариантах: в виде консольного приложения, в виде приложения-модуля расширения возможностей web-сервера и в виде самостоятельного сервера приложений.

Интеграция dbPager Server с web-сервером позволяет сочетать возможности динамической генерации web-содержимого с помощью приложений dbPager со статическим содержимым web-сервера, такими как файлы графики, сценариев на Javascript или таблиц стилей CSS.

Для интеграции dbPager Server с web-сервером требуется выбрать модуль расширения, совместимый с используемым вами web-сервером и настроить web-сервер на использование этого модуля. Процедура настройки для наиболее популярных web-серверов представлена ниже.

## Apache HTTP Server {#apache}

Для интеграции dbPager Server в популярный web-сервер [Apache HTTP Server](http://httpd.apache.org) используется dbPager Server в виде модуля расширения Apache (`mod_dbp`).

После установки этого модуля в вашу систему, как показано в разделах [Установка на Microsoft Windows](../setup/#setup_windows) или [Установка на GNU/Linux](../setup/#setup_linux), возможно потребуется дополнительно сконфигурировать web-сервер Apache HTTP Server, для чего в файл конфигурации Apache `httpd.conf` необходимо добавить следующие строки:

```
AddType application/x-httpd-dbp .dbp .dbpx
LoadModule dbpager_module "/usr/lib/apache2/modules/mod_dbp.so"
AddHandler dbpager_module .dbp .dbpx
```

где `/usr/lib/apache2/modules/mod_dbp.so` — путь к файлу модуля. В Windows-системе он может выглядеть как "C:/Program Files/dbPager Server/lib/mod_dbp.dll".

В зависимости от вашей сборки Apache HTTP Server, его конфигурационный файл может включать несколько конфигурационных файлов; в таком случае обратитесь к документации по вашей сборке для того, чтобы определить, где именно необходимо определить директивы загрузки модулей расширения. В зависимости от того, в каком месте конфигурации Apache будут определены эти директивы, вы можете разрешить использование приложений dbPager глобально или в отдельно взятом виртуальном сервере; в любом URL или ограничить использование приложений только определенными местами. Обратитесь к [документации](http://httpd.apache.org/docs/) Apache HTTP Server для того, чтобы более полно ознакомиться с процедурой настройки web-сервера Apache и форматом его конфигурационного файла.

После внесения изменений в конфигурацию web-сервера Apache, не забудьте перезапустить его, чтобы данные изменения вступили в силу.

## Microsoft Internet Information Server (IIS) {#microsoft}

При необходимости интеграции dbPager Server с web-сервером Microsoft (Microsoft IIS) следует использовать dbPager Server в виде модуля ISAPI (`dbp_isapi`).

После установки этого модуля в вашу систему, как показано в разделе [Установка на Microsoft Windows](../setup/#setup_windows), возможно потребуется дополнительно сконфигурировать IIS, для чего необходимо проделать следующие операции:

1. Перейдите в Панель Управления, раздел "Администрирование".

![setup_cp.png](../assets/setup_cp.png)

2. Запустите Internet Information Services (IIS) Manager и с помощью контекстного меню вызовите команду "Свойства" для web-сервера (Web Sites) или для конкретного web-сайта (если dbPager Server необходимо интегрировать только с определенным сайтом).

![setup_iis_mgr.png](../assets/setup_iis_mgr.png)

3. В открывшемся диалоговом окне перейдите на вкладку "Home Directory" и нажмите кнопку "Configuration" для изменения конфигурации приложения. Если кнопка "Configuration" недоступна, сначала создайте приложение для web-сайта с помощью кнопки "Create".

![setup_iis_dlg1.png](../assets/setup_iis_dlg1.png)

4. В открывшемся диалоге конфигурации приложения нажмите кнопку "Add" для добавления нового обработчика расширения файла.

![setup_iis_dlg2.png](../assets/setup_iis_dlg2.png)

5. В диалоговом окне добавления обработчика укажите имя файла ISAPI расширения dbPager Server (dbp_isapi.dll) и ассоциируемый с ним тип файлов (.dbp). Повторите операции 4-5 для ассоциации еще одного типа файла (.dbpx).

![setup_iis_dlg3.png](../assets/setup_iis_dlg3.png)

6. Подтвердите сохранение изменений и закройте диалоговое окно нажатием на кнопку "ОК". Перейдите в раздел "Web Service Extensions" окна Internet Information Services (IIS) Manager и убедитесь, что расширение web-сервера "dbPager Server" не запрещено ("Allowed"), либо разрешены все ISAPI расширения ("All unknown ISAPI extensions" - "Allowed").

![setup_iis_mgr2.png](../assets/setup_iis_mgr2.png)

7. С помощью контекстного меню выполните команду "Свойства" для локального компьютера. В открывшемся диалоговом окне нажмите кнопку "MIME Types..." для просмотра перечня зарегистрированных в IIS типов файлов.

![setup_iis_mgr3.png](../assets/setup_iis_mgr3.png)

В появившемся диалоговом окне нажмите кнопку "New..." для регистрации нового типа файла:

![setup_iis_mgr4.png](../assets/setup_iis_mgr4.png)

Добавьте тип файла "application/x-httpd-dbp" для расширения ".dbpx" и ".dbp".

После внесения изменений в конфигурацию web-сервера Microsoft IIS, не забудьте перезапустить его, чтобы данные изменения вступили в силу.

## Другие web-серверы {#other}

dbPager Server можно интегрировать с любым другим web-сервером, поддерживающим модули расширения Common Gateway Interface 1.1 (CGI). Большинство web-серверов (Apache, IIS, lighthttpd, nginx) имеют такую поддержку. Для интеграции с такими web-серверами необходимо использовать dbPager Server в виде модуля CGI (`dbp_cgi`). Обратитесь к документации на используемый вами web-сервер для того, чтобы узнать, каким образом в нем подключаются CGI-модули.

В качестве примера рассмотрим подключение dbPager Server как CGI модуля к web-серверу Apache HTTP Server, для чего в файл конфигурации Apache `httpd.conf` необходимо добавить следующие строки:

```
AddType application/x-httpd-dbp .dbp .dbpx
ScriptAlias /dbpager/ /usr/bin/
<Directory "/usr/bin">
  AllowOverride None
  Options ExecCGI -MultiViews -Indexes FollowSymLinks
  Order allow,deny
  Allow from all
</Directory>
Action  application/x-httpd-dbp /dbpager/dbp_cgi
```

где `/usr/bin` — каталог, в котором находится CGI модуль dbPager Server (в Windows-системах может выглядеть как "C:/Program Files/dbPager Server/bin"), а dbp_cgi — имя CGI-модуля (в Windows-системах выглядит как `dbp_cgi.exe`).

Использование dbPager Server в качестве модуля CGI имеет ряд недостатков, таких как недостаточная производительность работы при нагрузке, но и ряд преимуществ, например, возможность ограничения потребления системных ресурсов, поэтому для выбора варианта интеграции dbPager Server с конкретным web-сервером необходимо оценить преимущества и недостатки каждого из подходов, применительно к конкретному случаю.

Генерация самоподписанного сертификата

```
openssl genrsa -out pkey.pem 2048
	
```

```
openssl req -new -x509 -key pkey.pem -out cert.pem -days 365
	
```
