	-- Việt hóa: wrap at spaces (Vietnamese words), not at any character. width counts CJK chars as 1;
	-- Latin/Vietnamese letters (1-2 byte UTF-8 and U+1Exx) as 0.66, spaces as 0.25 (measured in game: ~0.63 / ~0.2; a line wider than the panel gets its font shrunk). CJK chars stay breakable
	-- one by one, and CJK closing punctuation never starts a line.
	local closing = { ["，"] = true, ["。"] = true, ["、"] = true, ["；"] = true, ["："] = true, ["”"] = true, ["）"] = true,
		["％"] = true, ["！"] = true, ["？"] = true, ["」"] = true, ["』"] = true, ["》"] = true };
	local lines, line, count = {}, {}, 0;
	local function flush()
		local s = string.gsub(table.concat(line), "%s+$", "");
		table.insert(lines, s);
		line, count = {}, 0;
	end;
	local word, ww = {}, 0;
	local function put(tok, w, nobreak)
		if count > 0 and count + w > width and not nobreak then flush(); end;
		table.insert(line, tok); count = count + w;
	end;
	local function endword()
		if #word > 0 then put(table.concat(word), ww); word, ww = {}, 0; end;
	end;
	for ch in string.gmatch(text or "", "[%z\1-\127\194-\244][\128-\191]*") do
		local b = string.byte(ch);
		if ch == "\n" then
			endword(); flush();
		elseif ch == " " or ch == "\t" or ch == "　" then
			endword();
			if count > 0 then table.insert(line, " "); count = count + 0.25; end;
		elseif string.len(ch) >= 3 and b >= 227 then
			-- CJK ideograph / full-width punctuation: its own breakable token
			endword(); put(ch, 1, closing[ch]);
		else
			table.insert(word, ch); ww = ww + 0.66;
		end;
	end;
	endword();
	if #line > 0 then flush(); end;
	return lines;
