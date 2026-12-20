/*
 * tag_regexp.cpp
 * This file is part of dbPager Server
 *
 * Copyright (C) 2008 - Dennis Prochko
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
 * along with dbPager Server; see the file COPYING.  If not, write to
 * the Free Software Foundation, Inc., 51 Franklin Street,
 * Fifth Floor, Boston, MA 02110-1301  USA
 */

#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>

#include <dcl/strutils.h>

#include "tag/tag_regexp.h"

namespace dbpager {

using namespace std;
using namespace dbp;

namespace {

	// RAII wrapper around a compiled PCRE2 regular expression.
	class regexp {
	public:
		explicit regexp(const string &expression) {
			int errornumber = 0;
			PCRE2_SIZE erroroffset = 0;
			_pattern = pcre2_compile(
				reinterpret_cast<const PCRE2_UCHAR *>(expression.data()),
				static_cast<PCRE2_SIZE>(expression.size()),
				PCRE2_CASELESS | PCRE2_MULTILINE | PCRE2_UTF,
				&errornumber,
				&erroroffset,
				nullptr);
			if (_pattern == nullptr) {
				PCRE2_UCHAR message[256];
				pcre2_get_error_message(errornumber, message, sizeof(message));
				ostringstream os;
				os << "regexp compile error at offset " << erroroffset
				   << ": " << reinterpret_cast<const char *>(message);
				throw dbp::exception(os.str());
			}
		}
		~regexp() {
			if (_pattern != nullptr)
				pcre2_code_free(_pattern);
		}
		// non-copyable
		regexp(const regexp &) = delete;
		regexp &operator=(const regexp &) = delete;

		pcre2_code *code() const {
			return _pattern;
		}

	private:
		pcre2_code *_pattern;
	};

} // anonymous namespace

void tag_regexp::execute(context &ctx, std::ostream &out, const tag *caller) const {
	string expression = get_parameter(ctx, "expr");
	if (expression.find('(') == string::npos)
		expression = string("(") + expression + string(")");
	string value = get_parameter(ctx, "value");
	string variable = get_parameter(ctx, "name");
	string with = get_parameter(ctx, "with");
	if (variable.empty()) {
		variable = "result";
	}
	regexp re(expression);
	pcre2_match_data *match_data = pcre2_match_data_create_from_pattern(re.code(), nullptr);
	if (match_data == nullptr)
		throw dbp::exception("pcre2_match_data_create_from_pattern failed");
	const PCRE2_UCHAR *subject = reinterpret_cast<const PCRE2_UCHAR *>(value.data());
	const PCRE2_SIZE subject_length = static_cast<PCRE2_SIZE>(value.size());
	PCRE2_SIZE *ovector = pcre2_get_ovector_pointer(match_data);
	if (!with.empty()) {
		// replace
		string result;
		PCRE2_SIZE start = 0;
		bool replaced = false;
		while (start <= subject_length) {
			int rc = pcre2_match(
				re.code(), subject, subject_length, start, 0, match_data, nullptr);
			if (rc < 0)
				break;
			PCRE2_SIZE start_offset = ovector[0];
			PCRE2_SIZE end_offset = ovector[1];
			result.append(value, start, start_offset - start);
			result.append(with);
			replaced = true;
			// advance past the match; guard against empty matches to avoid
			// an infinite loop
			start = (end_offset > start_offset) ? end_offset : start_offset + 1;
		}
		// append any trailing text after the last match
		if (start <= subject_length)
			result.append(value, start, subject_length - start);
		if (replaced) {
			// create context layer and execute folded tags
			ctx.enter();
			try {
				ctx.add_value(variable, result);
				// call inherited method
				tag_impl::execute(ctx, out, caller);
			}
			catch (...) {
				ctx.leave();
				throw;
			}
			// free context layer created
			ctx.leave();
		}
	} else {
		// search
		string found;
		PCRE2_SIZE start = 0;
		while (start <= subject_length) {
			int rc = pcre2_match(
				re.code(), subject, subject_length, start, 0, match_data, nullptr);
			if (rc < 0)
				break;
			PCRE2_SIZE start_offset = ovector[0];
			PCRE2_SIZE end_offset = ovector[1];
			found.assign(value, start_offset, end_offset - start_offset);
			// create context layer and execute folded tags
			ctx.enter();
			try {
				ctx.add_value(variable, found);
				// call inherited method
				tag_impl::execute(ctx, out, caller);
			}
			catch (...) {
				ctx.leave();
				throw;
			}
			// free context layer created
			ctx.leave();
			// advance past this match (avoid infinite loop on empty match)
			start = (end_offset > start_offset) ? end_offset : start_offset + 1;
		}
	}
	pcre2_match_data_free(match_data);
}

} // namespace
