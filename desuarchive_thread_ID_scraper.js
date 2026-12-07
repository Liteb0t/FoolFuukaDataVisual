// let total_got_threads = 0;
let processed_data = [];
const fileName = 'mu_prod_data';

function waitOneSecond(time) {
    return new Promise(resolve => setTimeout(resolve, time));
 }

async function getThreadsFromPage(page_number) {
	let page_json_data;
	let response = await fetch(`https://desuarchive.org/_/api/chan/search?board=mu&subject=%2Fprod%2F&page=${page_number}`);
	console.log(response);
	if (response.ok) {
		page_json_data = await response.json();
	}
	else {
		console.error("exited unsuccessfully: bad response at page " + page_number);
		return;
	}
	for (let post of page_json_data["0"]["posts"]) {
		processed_data.push(getThread(post));
	}
	// let got_threads = page_json_data["0"]["posts"].length;
	// total_got_threads += got_threads;
	let total_available_threads = page_json_data["meta"]["total_found"];
	if (page_number*25 >= total_available_threads) {
		console.log("Saved all threads, closing normally");
		
		downloadObjectAsJson(processed_data, `fileName_to_page_${page_number}.json`);
		return;
	}
	else {
		console.log(`Saved PPDs on page ${page_number}`);
		await waitOneSecond(5000);
		await getThreadsFromPage(page_number + 1);
	}
}

function getThread(post) {
	let thread_data = {
		"timestamp": post["timestamp"],
		"num": post["num"]
		// num replies to be added later
	};
	return thread_data;
}

// https://stackoverflow.com/a/30800715/18658154
  function downloadObjectAsJson(exportObj, exportName){
    var dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(exportObj));
    var downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href",     dataStr);
    downloadAnchorNode.setAttribute("download", exportName + ".json");
    document.body.appendChild(downloadAnchorNode); // required for firefox
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  }

// thread {"timestamp":1663266154,"num":"86033938"} seems to be missing?
getThreadsFromPage(0);
