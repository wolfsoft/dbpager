/*
 * environment.cpp
 * This file is part of dbPager Server
 *
 * Copyright (c) 2009 - Dennis Prochko <wolfsoft@mail.ru>
 *
 * dbPager Server is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation version 3.
 *
 * dbPager Server is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with dbPager Server; if not, write to the Free Software
 * Foundation, Inc., 51 Franklin St, Fifth Floor,
 * Boston, MA  02110-1301  USA
 */

#include <config.h>

#include <algorithm>

#include <libxml/parser.h>
#include <libxml/tree.h>
#include <mimetic/mimetic.h>
#include <json/json.h>

#include <dcl/filefs.h>

#include <dbpager/session.h>

#include <interpreter/environment.h>
#include <interpreter/interpreter.h>

namespace dbpager {

using namespace std;
using namespace dbp;
using namespace mimetic;

environment::environment(const interpreter &in): _session_factory(in.get_session()) {
	system = new system_context();
	global = new global_context(system);
	user = new user_context(global);
	session = new local_context(user);

	// initialize possible http environment variables
	session->add_value("CONTENT_TYPE", "text/plain");
}

environment::~environment() {
	delete session;
	delete user;
	delete global;
	delete system;
}

http_environment::http_environment(const interpreter &in, const dbp::http_request &r): environment(in), req(r) {
	try {
		_session_holder = _session_factory.create_session(req);
		_session_holder->load(*user);
		// add session id to variables
		session->add_value("SESSION", _session_holder->get_id());
	} catch (dbp::exception &e) {
		//TODO in.get_logger().warning(e.what());
		session->add_value("SESSION_ERROR", e.what());
	}
	session->add_value("SESSION_PERSISTENT", "0");
}

void http_environment::init_response(dbp::http_response &resp) {
	// convert system context variables into http headers
	for(auto v: system->get_values()) {
		auto n = v.first;
		transform(n.begin(), n.end(), n.begin(), ::tolower);
		resp.set_header(n, v.second);
	}

	// setup http response variables from environment variables
	resp.set_content_type(session->get_value("CONTENT_TYPE"));

	// no need any cookies on HEAD request
	if (req.get_method() == http_method::head)
		return;

	_session_holder->save(*user, resp);
};

context* environment::get_context() {
	return session;
}

void http_environment::parse_urlencoded(context &ctx,
  const dbp::http_request &req) {
	const char *value = req.get_content();
	if (value) {
		// split content data to parameters
		std::map<std::string, std::vector<std::string>> params;
		for (auto &p: tokenize()(value, "&")) {
			string param, value;
			tokenize()(p, param, value, false, "=");
			param = url().decode(param);
			value = url().decode(value);
			params[param].push_back(value);
		}
		for (auto &p: params) {
			const string &param = p.first;
			const std::vector<std::string> &values = p.second;
			if (values.size() == 1) {
				ctx.add_value(param, values[0]);
			} else {
				// concatenate values to string separated by comma
				std::string concatenated;
				for (auto &v: values) {
					if (!concatenated.empty())
						concatenated += ",";
					concatenated += v;
				}
				ctx.add_value(param, concatenated);
			}
		}
	}
}

void parse_mime(MimeEntity &me, context &ctx) {
	Header& h = me.header();
	if (h.contentDisposition().type() == "form-data") {
		ctx.add_value(h.contentDisposition().param("name"), me.body());
		ctx.add_value(h.contentDisposition().param("name") + "_size",
		  to_string<size_t>(me.body().length()));
		ctx.add_value(h.contentDisposition().param("name") + "_filename",
		  h.contentDisposition().param("filename"));
		ctx.add_value(h.contentDisposition().param("name") + "_content_type",
		  h.contentType().str());
	}
	MimeEntityList& parts = me.body().parts();
	for (MimeEntityList::iterator it = parts.begin();
	  it != parts.end(); ++it) {
		parse_mime(**it, ctx);
	}
}

void http_environment::parse_data(context &ctx, const dbp::http_request &req) {
	stringstream s(stringstream::in | stringstream::out | stringstream::binary);
	s << "Content-Type: " << req.get_content_type() << CRLF << CRLF;
	s.write(req.get_content(), req.get_content_size());
	s.seekg(0);
	istreambuf_iterator<char> bit(s), eit;
	MimeEntity me(bit, eit);
	parse_mime(me, ctx);
}

void http_environment::parse_plain(context &ctx, const dbp::http_request &req) {
	const char *value = req.get_content();
	// add entire content as a variable
	if (value) {
		string s;
		s.assign(value, req.get_content_size());
		ctx.add_value("content", s);
	}
}

void http_environment::parse_json(context &ctx, const dbp::http_request &req) {
	const char *value = req.get_content();
	if (value) {
		Json::Value root;
		Json::Reader reader;
		Json::FastWriter writer;
		if (!reader.parse(value, root)) {
			throw dbp::exception(_("invalid JSON structure of the request"));
		}
		ctx.add_value("content", writer.write(root));
		if (root.isObject()) {
			// parse json object members
			Json::Value::Members members = root.getMemberNames();
			for (Json::Value::Members::const_iterator i = members.begin(); i != members.end(); ++i) {
				if (root[*i].type() == Json::nullValue) {
					ctx.add_value(*i, std::string());
				} else if (root[*i].isConvertibleTo(Json::ValueType::stringValue)) {
					ctx.add_value(*i, root[*i].asString());
				} else {
					ctx.add_value(*i, writer.write(root[*i]));
				}
			}
		}
	}
}

void http_environment::init_custom_params() {
	// initialize default http request parameters
	for (http_request::http_headers::const_iterator i = req.all_headers().begin();
	  i != req.all_headers().end(); ++i) {
		string s = i->first;
		replace(s.begin(), s.end(), '-', '_');
		session->add_value(string("HTTP_") + s, i->second);
	}

	// extract name=value parameters from a query string
	std::map<string, std::vector<std::string>> params;
	for (auto &p: tokenize()(req.get_query_string(), "&")) {
		string param, value;
		tokenize()(p, param, value, false, "=");
		param = url().decode(param);
		value = url().decode(value);
		params[param].push_back(value);
	}
	for (auto &p: params) {
		const string &param = p.first;
		const std::vector<std::string> &values = p.second;
		if (values.size() == 1) {
			session->add_value(param, values[0]);
		} else {
			// concatenate values to string separated by comma
			std::string concatenated;
			for (auto &v: values) {
				if (!concatenated.empty())
					concatenated += ",";
				concatenated += v;
			}
			session->add_value(param, concatenated);
		}
	}

	// parse request parameters
	switch (req.get_method()) {
		case http_method::head:
			session->add_value("HTTP_METHOD", "GET");
			break;
		case http_method::get:
		case http_method::del:
			break;
		case http_method::query:
		case http_method::patch:
		case http_method::put:
		case http_method::post: {
			// parse content type
			string ct, cv;
			tokenize()(req.get_content_type(), ct, cv, false, ";");
			ct = trim()(ct);
			cv = trim()(cv);
			// select appropriate content parser method
			if (compare()(ct, "application/x-www-form-urlencoded"))
				parse_urlencoded(*session, req);
			else if (compare()(ct, "multipart/form-data"))
				parse_data(*session, req);
			else if (compare()(ct, "application/json"))
				parse_json(*session, req);
			else
				parse_plain(*session, req);
			break;
		}
		default: {
			// other http method
			parse_plain(*session, req);
			break;
		}
	}

	// Initialize standard CGI-like variables
	session->add_value("PATH_INFO", req.get_path_info());
	session->add_value("HTTP_METHOD", req.method());
	session->add_value("HTTP_REMOTE_ADDR", req.get_remote_addr());
	session->add_value("SERVER_NAME", req.get_server_name());
	session->add_value("SERVER_PORT", to_string<int>(req.get_server_port()));
	session->add_value("HTTPS", req.get_https() ? "on" : string(""));
}

std::string http_environment::get_path() {
	// determine request type (plain, restful, xml-rpc, soap) to parse
	if (req.get_method() == http_method::post &&
	  req.get_content_type() == "text/xml") {
		xmlDoc *doc = xmlParseMemory(req.get_content(),
		  req.get_content_size());
		xmlNode *root = nullptr;
		try {
			root = xmlDocGetRootElement(doc);
			if (!root)
				throw dbp::exception(_("invalid XML structure of the request"));
			if (strcmp((const char*)root->name, "methodCall") == 0) {
				// it's a XML-RPC request
				return req.get_path_translated();
			} else
			if (strcmp((const char*)root->name, "Envelope") == 0) {
				// it's a SOAP request
				return req.get_path_translated();
			}
			xmlFreeNode(root);
			xmlFreeDoc(doc);
	  	}
		catch (dbp::exception &e) {
			xmlFreeNode(root);
			xmlFreeDoc(doc);
		}
	}
	// it's a regular or RESTful request
	strings path = tokenize()(req.get_path_info(), "/");
	int cnt = 0;
	for (strings::const_iterator i = path.begin(); i != path.end(); ++i) {
		if (cnt > 0)
			session->add_value(string("arg") + to_string<int>(cnt), *i);
		++cnt;
	}
	return req.get_path_translated();
}

} // namespace
