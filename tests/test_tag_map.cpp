#include <iostream>
#include <sstream>
#include <string>

#include <dcl/application.h>
#include <dcl/strutils.h>

#include <dbpager/context.h>
#include <dbpager/tag_impl.h>
#include <tag/tag_map.h>

using namespace std;
using namespace dbp;
using namespace dbpager;

class test: public application {
public:
	test(): app(application::instance()) {
		app.on_execute(create_delegate(this, &test::on_execute));
	}
	int on_execute() {
		int failures = 0;
		if (!check(
		  "{\"a\":\"b\",\"n\":{\"c\":\"d\"},\"x\":[\"e\"],\"y\":[{\"f\":\"g\"}]}",
		  {{"a", "b"}, {"n", "{\"c\":\"d\"}\n"}, {"n_c", "d"},
		   {"x", "[\"e\"]\n"}, {"x_0", "e"},
		   {"y", "[{\"f\":\"g\"}]\n"}, {"y_0", "{\"f\":\"g\"}\n"}, {"y_0_f", "g"}})) {
			cerr << "nested object and array unfolding failed" << endl;
			++failures;
		}
		if (!check(
		  "{\"nested\":{\"items\":[[null,42,true,false,1.5,\"\"]]},\"object\":{},\"array\":[]}",
		  {{"nested", "{\"items\":[[null,42,true,false,1.5,\"\"]]}\n"},
		   {"nested_items", "[[null,42,true,false,1.5,\"\"]]\n"},
		   {"nested_items_0", "[null,42,true,false,1.5,\"\"]\n"},
		   {"nested_items_0_0", ""}, {"nested_items_0_1", "42"},
		   {"nested_items_0_2", "true"}, {"nested_items_0_3", "false"},
		   {"nested_items_0_4", "1.5"}, {"nested_items_0_5", ""},
		   {"object", "{}\n"}, {"array", "[]\n"}})) {
			cerr << "deep unfolding and scalar conversion failed" << endl;
			++failures;
		}
		if (!check("{}", {})) {
			cerr << "empty object did not clear the map" << endl;
			++failures;
		}
		return failures;
	}
	static application& get_instance() {
		return test().app;
	}
private:
	bool check(const string &json, const tag_map_from_json::string_map &expected) {
		local_context ctx;
		tag_map_from_json::string_map data = {{"stale", "value"}};
		ctx.add_value("@MAP@test", dbp::to_string<tag_map_from_json::string_map*>(&data));
		tag_map_from_json from_json;
		tag *name = new tag_impl();
		name->set_text("test");
		from_json.add_parameter("name", name);
		tag *text = new tag_impl();
		text->set_text(json);
		from_json.add_child(text);
		ostringstream out;
		from_json.execute(ctx, out, nullptr);
		return data == expected && out.str().empty();
	}
	application &app;
};

IMPLEMENT_APP(test::get_instance());