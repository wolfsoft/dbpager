---
title: "The dbp_odbc module"
description: "This section describes the dbPager language extension module dbp_odbc, which provides access to databases (DBMSs). These facilities include functions for executing SQL queries against databases and for managing transactions. All databases having an ODBC interface are supported, including PostgreSQL, MySQL, MS SQL, Oracle, and others."
---

> This section describes the dbPager language extension module dbp_odbc, which provides access to databases (DBMSs). These facilities include functions for executing SQL queries against databases and for managing transactions. All databases having an ODBC interface are supported, including PostgreSQL, MySQL, MS SQL, Oracle, and others.

## Introduction {#overview}

The `dbp_odbc` module, after being installed and registered in the system, provides the developer with several tags for working with DBMSs via the ODBC subsystem. These tags are registered in the `http://dbpager.org.ru/schemas/dbp/3.0/odbc` namespace.

To use them in a program, it is convenient to define an alias for this namespace at the very beginning of the program, after which you can use the module's tags with the prefix of this alias, for example:

```
<?xml version="1.0" encoding="ISO-8859-1" ?>

<!DOCTYPE dbp:module SYSTEM "http://dbpager.org.ru/schemas/dbp/3.0/module.dtd">

<dbp:module
  xmlns:dbp="http://dbpager.org.ru/schemas/dbp/3.0"
  xmlns:odbc="http://dbpager.org.ru/schemas/dbp/3.0/odbc"
  xmlns="http://www.w3.org/1999/xhtml">
  ...
  <odbc:database dsn="TestDB" user="sysdba" password="masterkey">
  ...
  </odbc:database>
  ...
</dbp:module>
```

Hereafter, when describing the module's tags, we will assume that the namespace alias is defined as `odbc.`.

Working with a database comes down to initializing a connection to the database, executing SQL queries in the context of the created connection, and managing transactions when necessary, which is considered in detail below.

## Initializing a connection to the DBMS {#database}

To initialize a connection to the database, the `odbc:database` tag is used:

```
<odbc:database dsn="имя" [id="имя"] [user="имя пользователя"] [password="пароль"]>
```

The required `dsn` (Data Source Name) parameter defines the name of the data source defined in the ODBC subsystem of your operating system. Depending on the type of ODBC subsystem (unixODBC, iODBC, Windows ODBC), the data source name can be set in different ways: unixODBC uses the `ODBCConfig` utility, iODBC uses the `iodbc-config` or `iodbcadm-gtk` utility, and Windows ODBC uses the corresponding Windows Control Panel applet. Consult the documentation for your ODBC subsystem to find out exactly how to define an ODBC data source.

The optional `id` parameter defines a synonym for the database name. It is used when it is necessary to work with several databases simultaneously. If the parameter is not defined, this connection to the database is considered the current default one.

The `user` parameter is the optional user name (login) for connecting to this data source, and the `password` parameter is the password for this user name.

If the connection to the database is established successfully, all the tags nested in `odbc:database` execute; otherwise a program exception is raised.

!!! example "working with two databases"
    This example creates connections to two databases — bank and docflow — after which all user numbers and names are selected from the bank database, and for each one a stored procedure is executed in the second database with arguments obtained from the first database.
    Input:
    ```
    <odbc:database dsn="bank" user="sysdba" password="masterkey">
      <odbc:database id="docs" dsn="docflow" user="sa" password="sa">
        <dbp:var name="description" value="Plan the meeting at monday">
          <odbc:query statement="select id, name from users">
            <odbc:query database="docs" statement="\{call task_add(:id, :description)\}" />
            <p>Task added for user {$name}.</p>
          </odbc:query>
        </dbp:var>
      </odbc:database>
    </odbc:database>
    ```
    Output:
    ```
    <p>Task added for user vasya_pupkin.</p>
    <p>Task added for user admin.</p>
    ```

## Executing queries against the DBMS {#queries}

To execute a query against the DBMS, the `odbc:query` tag is used. It must be nested in the `odbc:database` tag:

```
<odbc:query statement="SQL-запрос" [database="имя"] [parameters="parameter_1,parameter_2,...,parameter_n"]>
```

The tag's required `statement` parameter defines the text of the SQL query (statement) to be executed. The SQL query can contain query parameters — both named and unnamed. Named parameters of an SQL query are defined by a colon followed by the parameter name:

```
<odbc:query statement="select id from users where user_name = :p_name">
```

In this example the SQL query contains one parameter named `p_name`. Unnamed parameters are specified using a question mark, for example:

```
<odbc:query statement="insert into users (user_name, user_group) values (?, ?)">
```

The optional `database` parameter defines a synonym for the name of the database against which the query will be made. If the parameter is not defined, the query is considered to be made against the default database (with an undefined id parameter).

The optional `parameters` parameter initializes the unnamed query parameters, as shown below.

### Initializing query parameters

Named parameters are initialized when an SQL query executes by substituting the values of variables with the same name, defined in the given context:

```
<dbp:var name="p_name" value="Albert Hoffmann">
  <dbp:var name="p_group" value="Scientists">
    <odbc:query statement="insert into users (user_name, user_group) values (:p_name, :p_group)"/>
  </dbp:var>
</dbp:var>
```

To initialize unnamed query parameters, the tag's optional `parameters` parameter is used, in which the values of the unnamed parameters are listed separated by commas:

```
<dbp:var name="p_name" value="Albert Hoffmann">
  <dbp:var name="p_group" value="Scientists">
    <odbc:query statement="insert into users (user_name, user_group) values (?, ?)"
                 parameters="{$p_name},{$p_group}"/>
  </dbp:var>
</dbp:var>
```

The two code examples above lead to the same result. Using named and unnamed query parameters in one SQL query is allowed, although not recommended, because it reduces code readability.

When the value of the variable with which a query parameter will be initialized is not defined, the parameter is assumed to be initialized with the value NULL. In case of an error initializing query parameters, a program exception is raised.

### Executing a query

Following the initialization of query parameters, the query is executed against the DBMS. If an error occurs while executing the query, a program exception is raised. If the query executes successfully, then, depending on the type of query, the following actions are performed:

- If the query returns no results (for example DDL queries, insert, update, or delete-data queries), then as a result of executing the query a `rows_affected` variable will be created, which will be initialized with the number of rows in the DBMS table that were changed as a result of executing the query, after which all the tags nested in `odbc:query` will execute.
- If the query returns a result in the form of variables initialized with some value (for example, the result of executing a stored procedure), then when the query executes, variables with the same names as the query's result variables will be created, initialized with the values of those variables, after which all the tags nested in `odbc:query` will execute.
- If the query returns a result in the form of a data set (cursor), then variables with names corresponding to the names of the columns of the returned data set will be created, after which all the tags nested in `odbc:query` will execute as many times as there are rows in the returned data set. In each iteration, the values of the created variables will be initialized with the values of the corresponding columns from the next row of the returned data set.

To demonstrate using the results of query execution, let us give three simple examples demonstrating the operations of changing data in the DBMS, executing a stored procedure, and selecting data from tables.

!!! example "changing data"
    This example (for PostgreSQL) assumes that the bank database contains a users table with the fields active (boolean) — the account-active flag — and last_logon (timestamp) — the date and time of the last logon. This code blocks all accounts whose last logon date is more than 90 days ago.
    Input:
    ```
    <odbc:database dsn="bank" user="sysdba" password="masterkey">
      <odbc:query statement="update users set active = false where
                              (NOW() - last_logon) < INTERVAL '90 days'">
        <p>{$rows_affected} account(s) are disabled.</p>
      </dbp:query>
    </odbc:database>
    ```
    Output:
    ```
    <p>10 account(s) are disabled.</p>
    ```

!!! example "executing a stored procedure"
    This example (for PostgreSQL) assumes that the bank database contains a users table with the fields user_name and password (varchar) — the user name and password, respectively. In addition, it is assumed that the database contains a stored procedure with the following signature:
    This code checks the correctness of the entered user name and password; it is assumed that the variables user_name and user_password are defined.
    Input:
    ```
    <odbc:database dsn="bank" user="sysdba" password="masterkey">
      <odbc:query statement="\{call :passed = check_password(:user_name, :user_password)\}">
        <dbp:switch test="{$passed}">
          <dbp:case match="t"><p>You are logged in as {$user_name}.</p></dbp:case>
          <dbp:case match="f"><p>You are not logged in.</p></dbp:case>
        </dbp:switch>
      </dbp:query>
    </odbc:database>
    ```
    Output:
    ```
    <p>You are logged in as vasya_pupkin.</p>
    ```

!!! example "executing a data selection from a table"
    This example (for PostgreSQL) assumes that the bank database contains a users table with a structure similar to the previous examples.
    This code outputs a list of active users as an HTML table.
    Input:
    ```
    <odbc:database dsn="bank" user="sysdba" password="masterkey">
      <table>
        <tr>
          <td>Id</td>
          <td>Name</td>
          <td>Last logon</td>
        </tr>
        <odbc:query statement="select * from users where active = true">
          <tr>
            <td>{$id}</td>
            <td>{$user_name}</td>
            <td>{$last_logon}</td>
          </tr>
        </dbp:query>
      </table>
    </odbc:database>
    ```
    Output:
    ```
    <table>
      <tr>
        <td>Id</td>
        <td>Name</td>
        <td>Last logon</td>
      </tr>
      <tr>
        <td>1</td>
        <td>vasya_pupkin</td>
        <td>2008-10-03 00:43:42.304074</td>
      </tr>
      <tr>
        <td>2</td>
        <td>admin</td>
        <td>2008-10-02 00:00:00.102000</td>
      </tr>
    </table>
    ```

## Transactions {#transaction}

To combine several consecutive queries to the database into an indivisible (atomic) operation, forming one transaction, the `odbc:transaction` tag is used:

```
<odbc:transaction [database="имя"]>
```

The optional `database` parameter defines a synonym for the name of the database in which the transaction will be initialized. If the parameter is not defined, the transaction is considered to be started in the default database (with an undefined id parameter).

During execution, all the `odbc:query` tags nested in the `odbc:transaction` tag (with the same database as in the started transaction) will execute in the context of one transaction.

If, when some nested tag executes, a program exception is raised that is not caught by an exception handler, a transaction rollback will be invoked when exiting the `odbc:transaction` tag. All changes made to the database will then be cancelled.

If, as a result of executing the nested tags, no exceptional situation arose, or it was caught, the transaction will be committed when exiting the `odbc:transaction` tag.

!!! example "Changing a bank account"
    In financial operations at a bank, a sum is debited from one account and credited to another account. It is required that, in case of a debit error, the sum is not credited to the other account, and vice versa.
    Input:
    ```
    <odbc:database dsn="bank" user="sysdba" password="masterkey">
      id; balance&crlf;
      <odbc:query statement="select id, balance from accounts">
        {$id}; {$balance}&crlf;
      </dbp:query>
      <dbp:try>
        <odbc:transaction>
          <odbc:query statement="update accounts set balance = balance + 50 where id = 2"/>
          <!-- предположим, что триггер БД вызывает исключение при уменьшении значения
               поля ниже 0 в нижеследующем запросе -->
          <odbc:query statement="update accounts set balance = balance - 50 where id = 1"/>
          transfer ok.&crlf;
        </odbc:transaction>
        <dbp:catch>
          transfer failed.&crlf;
        </dbp:catch>
      </dbp:try>
      id;balance&crlf;
      <odbc:query statement="select id, balance from accounts">
        {$id};{$balance}&crlf;
      </dbp:query>
    </odbc:database>
    ```
    Output:
    ```
    id;balance
    1;30
    2;30
    transfer failed.
    id;balance
    1;30
    2;30
    ```

## Tips and recommendations {#tips}

- Use the dbPager Server runtime environment or the Apache or IIS web-server modules, if possible, to execute programs in which database operations occur fairly often. In these environments a pool of open database connections is initialized. Since connecting to a database is a fairly resource-intensive operation, using a pool of open connections significantly speeds up the process of connecting to the database. However, open database connections consume some server resources (including the permitted number of limited connection licenses), so the pool parameters can be tuned to obtain optimal performance.
- Use parameterized queries when you need to execute the same SQL command with different parameters several times. Preparing a query for execution is a fairly time-consuming operation, but the most recently prepared queries are cached, so consecutive queries that differ only in parameters, but not in the query text in the statement parameter, execute faster.
- Use dynamically changing SQL query text only when it is truly necessary; in other cases use query parameters — see [SQL injection](http://en.wikipedia.org/wiki/SQL_injection).

## References {#references}

[iODBC home page](http://www.iodbc.org/)

[unixODBC home page](http://www.unixodbc.org/)

[Microsoft Open Database Connectivity (ODBC)](http://msdn.microsoft.com/en-us/library/ms710252.aspx)
