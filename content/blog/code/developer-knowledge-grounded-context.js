const {DeveloperKnowledgeClient} = require('@google/developer-knowledge');

const client = new DeveloperKnowledgeClient();

async function retrieveGroundedContext() {
  const request = {
    query: 'How do I create a Cloud Storage bucket?',
    pageSize: 3,
  };

  try {
    // Disable autoPaginate so the client only fetches the requested page.
    const [chunks] = await client.searchDocumentChunks(request, {
      autoPaginate: false,
    });
    if (chunks.length === 0) {
      return;
    }

    const topChunk = chunks[0];
    const [doc] = await client.getDocument({name: topChunk.parent});

    console.log(`Source: ${doc.title} (${doc.uri})`);
    console.log(`Matched passage:\n${topChunk.content}`);
  } catch (err) {
    console.error(`error: failed to retrieve developer documentation: ${err.message}`);
  }
}
