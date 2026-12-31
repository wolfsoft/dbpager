---
title: "Integrating with a web server"
description: "This section describes how to integrate dbPager Server, as an extension module, into popular web servers such as Apache HTTP Server or Microsoft IIS."
---

> This section describes how to integrate dbPager Server, as an extension module, into popular web servers such as Apache HTTP Server or Microsoft IIS.

## Introduction {#overview}

The dbPager Server application is available in several forms: as a console application, as a web-server extension module, and as a standalone application server.

Integrating dbPager Server with a web server makes it possible to combine the dynamic web-content generation capabilities of dbPager applications with the web server's static content, such as graphics files, Javascript scripts, or CSS style sheets.

To integrate dbPager Server with a web server, you need to choose an extension module compatible with the web server you are using and configure the web server to use that module. The configuration procedure for the most popular web servers is given below.

## Apache HTTP Server {#apache}

To integrate dbPager Server into the popular [Apache HTTP Server](http://httpd.apache.org) web server, dbPager Server is used as an Apache extension module (`mod_dbp`).

After installing this module on your system, as shown in the [Installing on Microsoft Windows](../setup/#setup_windows) or [Installing on GNU/Linux](../setup/#setup_linux) sections, you may additionally need to configure the Apache HTTP Server web server. To do this, add the following lines to the Apache configuration file `httpd.conf`:

```
AddType application/x-httpd-dbp .dbp .dbpx
LoadModule dbpager_module "/usr/lib/apache2/modules/mod_dbp.so"
AddHandler dbpager_module .dbp .dbpx
```

where `/usr/lib/apache2/modules/mod_dbp.so` is the path to the module file. On a Windows system it might look like "C:/Program Files/dbPager Server/lib/mod_dbp.dll".

Depending on your Apache HTTP Server build, its configuration may include several configuration files; in that case, consult the documentation for your build to determine exactly where the extension-module loading directives need to be defined. Depending on where in the Apache configuration these directives are defined, you can allow the use of dbPager applications globally or in a single virtual server; in any URL; or restrict the use of applications to specific locations only. Consult the Apache HTTP Server [documentation](http://httpd.apache.org/docs/) to familiarize yourself more fully with the procedure for configuring the Apache web server and the format of its configuration file.

After making changes to the Apache web server configuration, remember to restart it so that the changes take effect.

## Microsoft Internet Information Server (IIS) {#microsoft}

If you need to integrate dbPager Server with a Microsoft web server (Microsoft IIS), you should use dbPager Server as an ISAPI module (`dbp_isapi`).

After installing this module on your system, as shown in the [Installing on Microsoft Windows](../setup/#setup_windows) section, you may additionally need to configure IIS. To do this, perform the following operations:

1. Open the Control Panel, "Administrative Tools" section.

![setup_cp.png](../assets/setup_cp.png)

2. Launch Internet Information Services (IIS) Manager and, using the context menu, invoke the "Properties" command for the web server (Web Sites) or for a specific web site (if dbPager Server needs to be integrated with only a particular site).

![setup_iis_mgr.png](../assets/setup_iis_mgr.png)

3. In the dialog box that opens, go to the "Home Directory" tab and click the "Configuration" button to change the application configuration. If the "Configuration" button is unavailable, first create an application for the web site using the "Create" button.

![setup_iis_dlg1.png](../assets/setup_iis_dlg1.png)

4. In the application configuration dialog that opens, click the "Add" button to add a new file-extension handler.

![setup_iis_dlg2.png](../assets/setup_iis_dlg2.png)

5. In the handler-addition dialog box, specify the name of the dbPager Server ISAPI extension file (dbp_isapi.dll) and the file type to associate with it (.dbp). Repeat operations 4-5 to associate another file type (.dbpx).

![setup_iis_dlg3.png](../assets/setup_iis_dlg3.png)

6. Confirm saving the changes and close the dialog box by clicking "OK". Go to the "Web Service Extensions" section of the Internet Information Services (IIS) Manager window and make sure that the "dbPager Server" web-server extension is not denied ("Allowed"), or that all ISAPI extensions are allowed ("All unknown ISAPI extensions" - "Allowed").

![setup_iis_mgr2.png](../assets/setup_iis_mgr2.png)

7. Using the context menu, run the "Properties" command for the local computer. In the dialog box that opens, click the "MIME Types..." button to view the list of file types registered in IIS.

![setup_iis_mgr3.png](../assets/setup_iis_mgr3.png)

In the dialog box that appears, click the "New..." button to register a new file type:

![setup_iis_mgr4.png](../assets/setup_iis_mgr4.png)

Add the file type "application/x-httpd-dbp" for the extensions ".dbpx" and ".dbp".

After making changes to the Microsoft IIS web server configuration, remember to restart it so that the changes take effect.

## Other web servers {#other}

dbPager Server can be integrated with any other web server that supports Common Gateway Interface 1.1 (CGI) extension modules. Most web servers (Apache, IIS, lighthttpd, nginx) provide such support. To integrate with such web servers, you need to use dbPager Server as a CGI module (`dbp_cgi`). Consult the documentation for the web server you are using to learn how CGI modules are attached in it.

As an example, let us consider attaching dbPager Server as a CGI module to the Apache HTTP Server web server. To do this, add the following lines to the Apache configuration file `httpd.conf`:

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

where `/usr/bin` is the directory containing the dbPager Server CGI module (on Windows systems it might look like "C:/Program Files/dbPager Server/bin"), and dbp_cgi is the name of the CGI module (on Windows systems it looks like `dbp_cgi.exe`).

Using dbPager Server as a CGI module has a number of drawbacks, such as insufficient performance under load, but also a number of advantages, for example the ability to limit system-resource consumption. Therefore, to choose how to integrate dbPager Server with a particular web server, you need to weigh the advantages and disadvantages of each approach for the specific case.

Generating a self-signed certificate

```
openssl genrsa -out pkey.pem 2048
	
```

```
openssl req -new -x509 -key pkey.pem -out cert.pem -days 365
	
```
